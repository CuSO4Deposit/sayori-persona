export type WorkerDependencies<Job> = {
  handle: (job: Job) => Promise<void>;
  complete: (job: Job) => void;
  now: () => number;
  log: (message: string) => void;
};

async function runOne<Job>(job: Job, deps: WorkerDependencies<Job>): Promise<void> {
  const startMs = deps.now();
  try {
    await deps.handle(job);
  } finally {
    const durationMs = deps.now() - startMs;
    const msg = `Job handle duration ${durationMs} ms.`
    deps.log(msg);
  }
  deps.complete(job);
}

export type JobRunner<Job> = (job: Job) => Promise<void>;

export function createJobRunner<Job>(deps: WorkerDependencies<Job>): JobRunner<Job> {
  return (job: Job) => runOne(job, deps);
}
