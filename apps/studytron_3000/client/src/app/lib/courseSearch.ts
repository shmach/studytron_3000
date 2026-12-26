import type { CourseBundle } from '@app/api/client';
import { computeProgress } from '@app/lib/progress';

export const COURSE_STATUS_FILTERS = [
  'all',
  'completed',
  'in_progress',
] as const;
export type CourseStatusFilter = (typeof COURSE_STATUS_FILTERS)[number];

function normalize(text: string): string {
  return text
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase()
    .trim();
}

export function filterCourses(
  bundles: CourseBundle[],
  query: string,
): CourseBundle[] {
  const terms = normalize(query).split(/\s+/).filter(Boolean);
  if (terms.length === 0) return bundles;

  return bundles.filter(({ course }) => {
    const haystack = normalize(
      [course.course, course.slug, course.goal].join(' '),
    );

    return terms.every((term) => haystack.includes(term));
  });
}

/** "In progress" is every course not completed, including the ones not started. */
export function filterCoursesByStatus(
  bundles: CourseBundle[],
  status: CourseStatusFilter,
): CourseBundle[] {
  if (status === 'all') return bundles;

  return bundles.filter(({ course }) => {
    // Compare the counts, not `percent`: it is rounded, so 199 of 200 topics is also 100.
    const { completedTopics, totalTopics } = computeProgress(course);
    const isCompleted = totalTopics > 0 && completedTopics === totalTopics;
    return isCompleted === (status === 'completed');
  });
}
