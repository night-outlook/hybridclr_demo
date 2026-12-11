    now = g1_backend_clock_ns();
    if (p01_control_init(&control, now, 120)) {
        controller_fault(d, P01_FAULT_CLOCK, 1);
        stop_and_exit(d);
    }
    atomic_store_explicit(&d->setup_start_ns, now, memory_order_relaxed);
    atomic_store_explicit(&d->setup_end_ns, control.setup_end_ns, memory_order_release);
    atomic_store_explicit(&d->boot, 1, memory_order_release);
    last = now;

    /* Running controller: fixed arithmetic, atomics, clock and nanosleep only. */
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        unsigned actions;
        now = controller_sample(d, &last);
        if (!now) stop_and_exit(d);
        fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
        if (mode == P01_MODE_OBSERVE &&
            atomic_load_explicit(&d->observe_go, memory_order_acquire)) {
            if (fault && now >= cleanup_deadline(d, fault)) stop_and_exit(d);
            if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
                uint64_t fresh = controller_sample(d, &last);
                if (!fresh) stop_and_exit(d);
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
        if (actions & P01_ACTION_KILL)
            min_nonzero(&d->kill_started_ns, control.kill_ns);
        if ((actions & (P01_ACTION_TERM | P01_ACTION_KILL)) &&
            atomic_load_explicit(&d->backend_initialized, memory_order_acquire)) {
            /* A delayed TERM can already be KILL or STOP. Import a fault
             * that raced the sample, including a pre-initialization fault. */
            now = controller_sample(d, &last);
            if (!now) stop_and_exit(d);
            backend_fault = atomic_load_explicit(&d->shared_first_fault_ns,
                                                  memory_order_acquire);
            p01_control_fault(&control, fault_reason(d, backend_fault), backend_fault);
            kill = atomic_load_explicit(&d->kill_started_ns, memory_order_acquire);
            if (kill) p01_control_kill_started(&control, kill);
            if (p01_control_tick(&control, now) & P01_ACTION_STOP) stop_and_exit(d);
            (void)g1_backend_fault(&d->backend, G1_BF_EXTERNAL, control.first_fault_ns);
            if (control.kill_issued) {
                min_nonzero(&d->kill_started_ns, control.kill_ns);
                g1_backend_command(&d->backend, G1_BC_KILL, control.cleanup_end_ns,
                                   control.kill_ns);
            } else {
                g1_backend_command(&d->backend, G1_BC_TERM, control.cleanup_end_ns, now);
            }
        }

        if (control.phase == P01_SETUP && !control.first_fault_ns &&
            !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire) &&
            (mode == P01_MODE_OBSERVE
                ? atomic_load_explicit(&d->observe_ready, memory_order_acquire)
                : atomic_load_explicit(&d->launch_ready, memory_order_acquire))) {
            now = controller_sample(d, &last);
            if (!now) stop_and_exit(d);
            fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
            if (fault) {
                if (now >= cleanup_deadline(d, fault)) stop_and_exit(d);
                continue;
            }
            if (mode == P01_MODE_OBSERVE) {
                uint64_t duration = atomic_load_explicit(&d->observe_total_ns,
                                                        memory_order_relaxed);
                atomic_store_explicit(&d->observe_start_ns, now, memory_order_relaxed);
                atomic_store_explicit(&d->observe_end_ns, add(now, duration),
                                      memory_order_relaxed);
                atomic_store_explicit(&d->observe_go, 1, memory_order_release);
                continue; /* Even an immediately completed observation uses its own branch. */
            }
            if (p01_control_submit(&control, now,
                    atomic_load_explicit(&d->prepared, memory_order_acquire) != 0)) {
                if (control.phase == P01_INVALID) {
                    controller_fault(d, P01_FAULT_CLOCK, now);
                    stop_and_exit(d);
                }
                controller_fault(d, P01_FAULT_PROTOCOL, now);
            } else {
                atomic_store_explicit(&d->attempt_t0_ns, now, memory_order_relaxed);
                atomic_store_explicit(&d->attempt_end_ns, control.attempt_end_ns,
                                      memory_order_relaxed);
                atomic_store_explicit(&d->attempt_armed, 1, memory_order_release);
                if (g1_backend_start(&d->backend, now, control.attempt_end_ns))
                    controller_fault(d, P01_FAULT_PROTOCOL, now);
            }
        }
        note_completion(d, &control, &process_noted, now);
        if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
            uint64_t fresh = controller_sample(d, &last);
            if (!fresh) stop_and_exit(d);
            /* Re-read publications after done: completion may race this loop. */
            note_completion(d, &control, &process_noted, fresh);
            if (process_exit_ready(d, &control, now, fresh)) _Exit(0);
            stop_and_exit(d);
        }
        (void)nanosleep(&idle_delay, NULL);
    }
    controller_fault(d, P01_FAULT_PROTOCOL, last);
    stop_and_exit(d);
