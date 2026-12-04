"""Python scheduler: runs the batch job every SCHEDULE_MINUTES minutes."""
import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from batch_predict import run_batch
from config import SCHEDULE_MINUTES

log = logging.getLogger("scheduler")


def safe_job() -> None:
    try:
        run_batch()
    except Exception:
        log.exception("Batch job failed; will retry on next tick.")


if __name__ == "__main__":
    sched = BlockingScheduler()
    sched.add_job(safe_job, "interval", minutes=SCHEDULE_MINUTES,
                  max_instances=1, coalesce=True)
    safe_job()  # run once immediately on start
    log.info("Scheduler started: every %d minutes. Ctrl+C to stop.", SCHEDULE_MINUTES)
    try:
        sched.start()
    except (KeyboardInterrupt, SystemExit):
        pass
