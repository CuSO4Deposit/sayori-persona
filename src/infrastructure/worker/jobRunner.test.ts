import { expect, test } from "bun:test";
import { createJobRunner, WorkerDependencies } from "./jobRunner"

test("When task is successfully handled, `complete` should be called once and only once, and the correct job should be passed in.", async () => {
  type Job = string;
  const job: Job = "This is a job."
  const handle = async (_: Job) => { return }

  const completedJobs: Job[] = [];
  const complete = (job: Job) => { completedJobs.push(job) } 

  const now = () => 114514;
  const log = () => {};
  const workerDependencies: WorkerDependencies<Job> = { handle, complete, now, log };

  const runner = createJobRunner<Job>(workerDependencies);
  await runner(job);

  expect(completedJobs).toEqual([job]);
})

test("`complete` should not be called when `handle` has not finished", async () => {
  type Job = string;
  const job: Job = "This is a job."
  const { promise, resolve } = Promise.withResolvers<void>();
  const handle = async (_: Job) => promise;
  const completedJobs: Job[] = [];
  const complete = (job: Job) => { completedJobs.push(job) } 

  const now = () => 114514;
  const log = () => {};
  const workerDependencies: WorkerDependencies<Job> = { handle, complete, now, log };

  const runner = createJobRunner<Job>(workerDependencies);
  const result = runner(job);
  expect(completedJobs).toBeEmpty();
  resolve();
  await result;
  expect(completedJobs).toEqual([job]);
})

test("When `handle` failed, `complete` should not be called, and error should be thrown", async () => {
  type Job = string;
  const job: Job = "This is a job."
  const handle = async (_: Job) => { throw Error("114514") };
  const completedJobs: Job[] = [];
  const complete = (job: Job) => { completedJobs.push(job) } 
  
  const now = () => 114514;
  const log = () => {};
  const workerDependencies: WorkerDependencies<Job> = { handle, complete, now, log };

  const runner = createJobRunner<Job>(workerDependencies);
  await expect(runner(job)).rejects.toThrow("114514");
  expect(completedJobs).toEqual([]);
})

test("Duration of job handling is recorded correctly", async () => {
  type Job = string;
  const job: Job = "This is a job."
  const handle = async (_: Job) => {};
  const complete = (_: Job) => {} 

  const timestamps = [1000, 4444, 5000, 6666];
  let nextTimestamp = 0;
  const now = () => timestamps[nextTimestamp++]!;

  const logList: string[] = [];
  const log = (msg: string) => { logList.push(msg) };
  const workerDependencies: WorkerDependencies<Job> = { handle, complete, now, log };

  const runner = createJobRunner<Job>(workerDependencies);
  await runner(job);
  expect(logList[0]).toContain("3444");

  const handleFailed = async (_: Job) => { throw Error("114514"); };
  const workerDependenciesFailed: WorkerDependencies<Job> = { handle: handleFailed, complete, now, log };
  const runnerFailed = createJobRunner<Job>(workerDependenciesFailed);
  await expect(runnerFailed(job)).rejects.toThrow("114514");
  expect(logList[1]).toContain("1666");
})
