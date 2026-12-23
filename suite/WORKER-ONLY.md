# Aurora Accelerator — worker-only preview

Aurora adjusts Steam's background shader worker count, not game graphics or
the compiler executable. No daemon, remote-control integration, telemetry,
or automatic tuning. The optional interface probe is isolated and read-only.

Run `python3 worker_control.py status` to see the local setting. For an
explicit opt-in on a validated native Linux Steam build, fully exit Steam
(including shader jobs), then run `python3 worker_control.py enable --workers 8 --confirm`.
Restart Steam manually. Eight workers are not proven faster on every workload.
A lower worker count between 2 and 8 may be selected on first enable, limited
by the available logical CPUs. Unknown compiler builds stay unchanged.
Existing worker directives or externally changed configurations are refused.

To restore the exact previous configuration, fully exit Steam and run
`python3 worker_control.py disable --confirm`. A private durable receipt retains
the prior bytes, including the absence of a configuration file. Never share
the receipt. If an install was interrupted, inspect status before retrying;
conflicting files require manual review. Steam itself manages its executable.
No root access is needed. This is a preview, not a performance guarantee.
