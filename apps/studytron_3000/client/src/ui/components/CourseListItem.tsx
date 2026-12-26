import { CheckCircle, Info, Play } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';

import type { CourseBundle } from '@app/api/client';
import { computeProgress } from '@app/lib/progress';
import { coursePath } from '@app/lib/routes';
import { CourseCard } from '@ui/components/CourseCard';
import { Button } from '@ui/components/ui/Button';
import {
  Dialog,
  DialogContent,
  DialogTitle,
  DialogTrigger,
} from '@ui/components/ui/Dialog';

/** One row of the course list: play and title go to the course, info opens its card in a dialog. */
export function CourseListItem({ bundle }: { bundle: CourseBundle }) {
  const { t } = useTranslation();
  const { course } = bundle;
  const { completedTopics, totalTopics, isCompleted } = computeProgress(course);

  return (
    <div className="hover:bg-muted/50 flex items-center gap-3 px-3 py-2 transition-colors">
      {/* One link for the icon and the title: a bigger target and a single tab stop. */}
      <Link
        to={coursePath(course.slug)}
        title={t('courses.open')}
        className="group focus-visible:ring-ring/50 flex min-w-0 grow items-center gap-3 rounded-md outline-none focus-visible:ring-[3px]"
      >
        <span className="group-hover:bg-accent flex size-9 shrink-0 items-center justify-center rounded-md transition-colors">
          {isCompleted ? (
            <CheckCircle className="size-4 text-emerald-500" />
          ) : (
            <Play className="size-4 text-blue-500" />
          )}
        </span>
        <span className="truncate font-medium">{course.course}</span>
      </Link>
      <span className="text-muted-foreground shrink-0 text-sm tabular-nums">
        <span aria-hidden="true">
          {completedTopics}/{totalTopics}
        </span>
        <span className="sr-only">
          {t('courses.topicsCompleted', {
            completed: completedTopics,
            total: totalTopics,
          })}
        </span>
      </span>
      <Dialog>
        <DialogTrigger asChild>
          <Button
            variant="ghost"
            size="icon"
            aria-label={t('courses.detailsNamed', { course: course.course })}
            title={t('courses.details')}
          >
            <Info />
          </Button>
        </DialogTrigger>
        {/* The card brings its own border, background and padding. */}
        <DialogContent
          aria-describedby={undefined}
          className="border-none bg-transparent p-0 sm:max-w-md"
        >
          <DialogTitle className="sr-only">{course.course}</DialogTitle>
          <CourseCard bundle={bundle} />
        </DialogContent>
      </Dialog>
    </div>
  );
}
