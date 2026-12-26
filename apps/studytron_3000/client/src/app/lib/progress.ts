import type { Course, TopicStatus } from '@app/api/client';

export interface CourseProgress {
  totalTopics: number;
  completedTopics: number;
  /** Count of topics per status, always including every status key. */
  byStatus: Record<TopicStatus, number>;
  /** 0-100, rounded. */
  percent: number;
  /** Every topic is done. Do not use `percent === 100`: it is rounded (199 of 200 is 100). */
  isCompleted: boolean;
}

const EMPTY_STATUS_COUNT: Record<TopicStatus, number> = {
  pending: 0,
  in_progress: 0,
  completed: 0,
  review: 0,
};

/** Aggregate topic-meta status across all modules of a course. */
export function computeProgress(course: Course): CourseProgress {
  const byStatus = { ...EMPTY_STATUS_COUNT };
  let totalTopics = 0;

  for (const module of course.modules) {
    for (const topic of module.topics) {
      totalTopics += 1;
      byStatus[topic.meta.status] += 1;
    }
  }

  const completedTopics = byStatus.completed;
  const percent =
    totalTopics === 0 ? 0 : Math.round((completedTopics / totalTopics) * 100);

  const isCompleted = totalTopics > 0 && completedTopics === totalTopics;

  return { totalTopics, completedTopics, byStatus, percent, isCompleted };
}
