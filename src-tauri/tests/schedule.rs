use hy_home_receiver::domain::schedule::Schedule;
use std::time::{Duration, Instant};

const MINUTE: Duration = Duration::from_secs(60);

#[test]
fn it_starts_when_ready_and_then_every_15_minutes() {
    let mut schedule = Schedule::default();
    let now = Instant::now();
    assert!(!schedule.start(now, false, false));
    assert_eq!(schedule.next(now), None);
    assert!(schedule.start(now, true, false));
    assert_eq!(schedule.next(now), Some(15 * MINUTE));
    assert!(!schedule.start(now + 14 * MINUTE, true, false));
    assert_eq!(schedule.next(now + 14 * MINUTE), Some(MINUTE));
    assert!(schedule.start(now + 15 * MINUTE, true, false));
    assert!(!schedule.start(now + 29 * MINUTE, true, false));
    assert!(schedule.start(now + 30 * MINUTE, true, false));
}

#[test]
fn it_starts_at_once_behind_a_long_sleep_or_a_long_run() {
    let mut schedule = Schedule::default();
    let now = Instant::now();
    assert!(schedule.start(now, true, false));
    let late = now + 600 * MINUTE;
    assert_eq!(schedule.next(late), Some(Duration::ZERO));
    // Once, and not for each time that was missed.
    assert!(schedule.start(late, true, false));
    assert!(!schedule.start(late + MINUTE, true, false));
}

#[test]
fn a_run_that_a_person_asks_for_moves_the_next_one() {
    let mut schedule = Schedule::default();
    let now = Instant::now();
    assert!(schedule.start(now, true, false));
    assert!(schedule.start(now + 10 * MINUTE, true, true));
    assert!(!schedule.start(now + 15 * MINUTE, true, false));
    assert!(schedule.start(now + 25 * MINUTE, true, false));
    assert!(!schedule.start(now + 26 * MINUTE, false, true));
}

#[test]
fn it_stops_when_not_ready_and_starts_when_ready_again() {
    let mut schedule = Schedule::default();
    let now = Instant::now();
    assert!(schedule.start(now, true, false));
    assert!(!schedule.start(now + 20 * MINUTE, false, false));
    assert_eq!(schedule.next(now + 20 * MINUTE), None);
    assert!(schedule.start(now + 21 * MINUTE, true, false));
    assert!(!schedule.start(now + 22 * MINUTE, false, false));
    assert!(schedule.start(now + 23 * MINUTE, true, false));
}

#[test]
fn a_time_before_the_last_start_does_no_harm() {
    let mut schedule = Schedule::default();
    let now = Instant::now() + 60 * MINUTE;
    assert!(schedule.start(now, true, false));
    assert!(!schedule.start(now - 30 * MINUTE, true, false));
    assert!(schedule.start(now + 15 * MINUTE, true, false));
}
