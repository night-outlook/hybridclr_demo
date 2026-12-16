                lastPhase = 210;
                attempted = 1;
                int reflection = -1, delegated = -1, caught = 0;
                R03_IRW_Trace(210, 1, s_canary, 0, 0);
                try { reflection = (int)keep.Invoke(receiver, null); }
                catch (Exception) { caught |= 1; }
                R03_IRW_Trace(212, reflection, caught, s_canary, 0);
                try { delegated = cached(); }
                catch (Exception) { caught |= 2; }
                R03_IRW_Trace(213, delegated, caught, s_canary, 0);
                try { canary.Invoke(null, null); succeeded = 1; }
                catch (Exception) { caught |= 4; }
                R03_IRW_Trace(211, succeeded, s_canary, caught, 0);
                lastPhase = 220;
                after = s_canary;
                R03_IRW_Trace(220, before, after, attempted, succeeded);
                if (failure ? (caught != 7 || succeeded != 0 || after != 1) :
                    (caught != 0 || reflection != 42 || delegated != 42 || succeeded != 1 || after != 2))
                    attempted = -1;
