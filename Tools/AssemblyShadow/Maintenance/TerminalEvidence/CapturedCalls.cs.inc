                Need(R03_CapturedCheckpoint(0) == 1, "Clean generation after Commit");
                // Resolve only after the active world was published.
                var type = Type.GetType("R03.Node, Methods", true);
                var receiver = Activator.CreateInstance(type);
                var method = type.GetMethod("Keep", BindingFlags.Instance | BindingFlags.Public,
                                            null, Type.EmptyTypes, null);
                var field = type.GetField("stable", BindingFlags.Instance | BindingFlags.NonPublic);
                var canary = typeof(R03CapturedGenericPlayer).GetMethod("CountCall",
                    BindingFlags.Static | BindingFlags.NonPublic);
                Need(method != null && method.DeclaringType == type && method.ReturnType == typeof(int)
                     && field != null && field.DeclaringType == type && field.FieldType == typeof(int)
                     && canary != null && counter == 0, "Active receiver shape");
                var call = (Func<int>)Delegate.CreateDelegate(typeof(Func<int>), receiver, method);
                Need(call.GetInvocationList().Length == 1 && ReferenceEquals(call.Target, receiver)
                     && (int)field.GetValue(receiver) == 0, "Fresh single-cast receiver");
                Need((int)method.Invoke(receiver, null) == 42 && (int)field.GetValue(receiver) == 1,
                     "Healthy reflection");
                Need(call() == 42 && (int)field.GetValue(receiver) == 2, "Healthy delegate");
                canary.Invoke(null, null);
                Need(counter == 1, "Healthy independent AOT canary");
                var handle = GCHandle.Alloc(receiver, GCHandleType.Normal);
                try { Need(R03_IR_BindActiveField(GCHandle.ToIntPtr(handle)) == 1, "Pin field"); }
                finally { handle.Free(); }
                var first = GCHandle.Alloc(method);
                try
                {
                    var second = GCHandle.Alloc(canary);
                    try { Need(R03_CapturedBind(GCHandle.ToIntPtr(first), GCHandle.ToIntPtr(second)) == 1,
                               "Bind reflection methods"); }
                    finally { second.Free(); }
                }
                finally { first.Free(); }
                Need(R03_SampleOpen(output + ".calls.jsonl", Hash(requestBytes)) == 1, "Open call trace");
                if (R03_IRG_Probe() != 1 || R03_Sample(0, 0, counter) != 1)
                { R03_IR_Exit(2); return; }
                // Inline sites avoid introducing a fourth managed entry after failure.
                int caught = 0;
                if (R03_CapturedBoundary(1, 0) != 1) { R03_IR_Exit(2); return; }
                try { method.Invoke(receiver, null); }
                catch (Exception) { caught = 1; }
                if (R03_CapturedBoundary(1, 1) != 1 || R03_Sample(1, caught, counter) != 1) { R03_IR_Exit(2); return; }
                caught = 0;
                if (R03_CapturedBoundary(2, 0) != 1) { R03_IR_Exit(2); return; }
                try { call(); }
                catch (Exception) { caught = 1; }
                if (R03_CapturedBoundary(2, 1) != 1 || R03_Sample(2, caught, counter) != 1) { R03_IR_Exit(2); return; }
                caught = 0;
                if (R03_CapturedBoundary(3, 0) != 1) { R03_IR_Exit(2); return; }
                try { canary.Invoke(null, null); }
                catch (Exception) { caught = 1; }
                if (R03_CapturedBoundary(3, 1) != 1 || R03_Sample(3, caught, counter) != 1 ||
                    R03_CapturedBoundary(4, 0) != 1 || R03_IRG_AttemptRuntimeInvoke() != 1 ||
                    R03_CapturedBoundary(4, 1) != 1 ||
                    R03_Sample(4, 0, counter) != 1 || R03_IRG_Seal() != 1 || R03_IRB1_Seal(15, 1) != 1)
                { R03_IR_Exit(2); return; }
                R03_IR_Exit(0);
