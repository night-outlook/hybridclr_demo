    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        unsigned actions;
        now = g1_backend_clock_ns();
        if (!now || now == UINT64_MAX || now < last) {
            controller_fault(d, P01_FAULT_CLOCK, last);
            stop_and_exit(d);
        }
        last = now;
        if (atomic_load_explicit(&interrupted, memory_order_relaxed))
            controller_fault(d, P01_FAULT_INTERRUPTED, now);
        cutoff = active_deadline(d);
        if (now >= cutoff) controller_fault(d, deadline_reason(d), cutoff);
        if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire)) {
            backend_fault = atomic_load_explicit(&d->backend.first_fault_ns,
                                                  memory_order_acquire);
            if (backend_fault) min_nonzero(&d->shared_first_fault_ns, backend_fault);
            kill = atomic_load_explicit(&d->backend.kill_started_ns, memory_order_acquire);
            if (kill) min_nonzero(&d->kill_started_ns, kill);
        }
        fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
        /* COMPLETE in the pure reducer cannot immunize a later live fault. */
        if (cleanup_expired(d, now)) stop_and_exit(d);

        if (mode == P01_MODE_OBSERVE &&
            atomic_load_explicit(&d->observe_go, memory_order_acquire)) {
            if (fault && now >= cleanup_deadline(d, fault)) stop_and_exit(d);
            if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
                uint64_t fresh = g1_backend_clock_ns();
                if (observation_exit_ready(d, now, fresh)) _Exit(0);
                stop_and_exit(d);
            }
            (void)nanosleep(&idle_delay, NULL);
            continue;
        }

        cutoff = atomic_load_explicit(&d->setup_end_ns, memory_order_acquire);
        if (cutoff < control.setup_end_ns) control.setup_end_ns = cutoff;
        if (fault) p01_control_fault(&control, fault_reason(d, fault), fault);
        kill = atomic_load_explicit(&d->kill_started_ns, memory_order_acquire);
        if (kill) p01_control_kill_started(&control, kill);
        actions = p01_control_tick(&control, now);
        if (control.first_fault_ns)
            min_nonzero(&d->shared_first_fault_ns, control.first_fault_ns);
        if (actions & P01_ACTION_STOP) stop_and_exit(d);
        if (actions & P01_ACTION_KILL) {
            min_nonzero(&d->kill_started_ns, control.kill_ns);
            if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire))
                g1_backend_command(&d->backend, G1_BC_KILL, control.cleanup_end_ns);
        } else if (actions & P01_ACTION_TERM) {
            if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire))
                g1_backend_command(&d->backend, G1_BC_TERM, control.cleanup_end_ns);
        }

        if (control.phase == P01_SETUP && !control.first_fault_ns &&
            !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire)) {
            if (mode == P01_MODE_OBSERVE &&
                atomic_load_explicit(&d->observe_ready, memory_order_acquire)) {
                uint64_t arm = g1_backend_clock_ns();
                uint64_t duration = atomic_load_explicit(&d->observe_total_ns,
                                                        memory_order_relaxed);
                cutoff = atomic_load_explicit(&d->setup_end_ns, memory_order_acquire);
                if (!arm || arm < now) {
                    controller_fault(d, P01_FAULT_CLOCK, now);
                    continue;
                }
                if (arm >= cutoff) {
                    controller_fault(d, P01_FAULT_SETUP, cutoff);
                    continue;
                }
                if (atomic_load_explicit(&d->shared_first_fault_ns,
                                          memory_order_acquire)) continue;
                now = arm;
                last = arm;
                atomic_store_explicit(&d->observe_start_ns, arm, memory_order_relaxed);
                atomic_store_explicit(&d->observe_end_ns, add(arm, duration),
                                      memory_order_relaxed);
                atomic_store_explicit(&d->observe_go, 1, memory_order_release);
                continue; /* Even an immediately completed observation uses its own branch. */
            } else if (mode != P01_MODE_OBSERVE &&
                atomic_load_explicit(&d->launch_ready, memory_order_acquire)) {
                uint64_t arm = g1_backend_clock_ns();
                cutoff = atomic_load_explicit(&d->setup_end_ns, memory_order_acquire);
                if (!arm || arm < now) {
                    controller_fault(d, P01_FAULT_CLOCK, now);
                    continue;
                }
                if (arm >= cutoff) {
                    controller_fault(d, P01_FAULT_SETUP, cutoff);
                    continue;
                }
                if (atomic_load_explicit(&d->shared_first_fault_ns,
                                          memory_order_acquire)) continue;
                now = arm;
                last = arm;
                if (p01_control_submit(&control, arm,
                        atomic_load_explicit(&d->prepared, memory_order_acquire) != 0)) {
                    controller_fault(d, P01_FAULT_PROTOCOL, arm);
                } else {
                    atomic_store_explicit(&d->attempt_t0_ns, arm, memory_order_relaxed);
                    atomic_store_explicit(&d->attempt_end_ns, control.attempt_end_ns,
                                          memory_order_relaxed);
                    atomic_store_explicit(&d->attempt_armed, 1, memory_order_release);
                    if (g1_backend_start(&d->backend, arm, control.attempt_end_ns))
                        controller_fault(d, P01_FAULT_PROTOCOL, arm);
                }
            }
        }
        note_completion(d, &control, &process_noted, now);
        if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
            uint64_t fresh = g1_backend_clock_ns();
            /* Re-read publications after done: completion may race this loop. */
            note_completion(d, &control, &process_noted, fresh);
            if (process_exit_ready(d, &control, now, fresh)) _Exit(0);
            stop_and_exit(d);
        }
        (void)nanosleep(&idle_delay, NULL);
    }
