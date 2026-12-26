import {
  BookOpen,
  Calendar,
  CircleCheck,
  Dumbbell,
  Layers,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';

import type { CourseBundle } from '@app/api/client';
import { dateFormatter } from '@app/lib/dateFormatter';
import { computeProgress } from '@app/lib/progress';
import { coursePath } from '@app/lib/routes';
import { ProgressBar } from '@ui/components/ProgressBar';
import { Badge } from '@ui/components/ui/Badge';
import { Button } from '@ui/components/ui/Button';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@ui/components/ui/Card';

export function CourseCard({ bundle }: { bundle: CourseBundle }) {
  const { t, i18n } = useTranslation();
  const { course, lessons, exercise_sets } = bundle;
  const progress = computeProgress(course);

  return (
    <Card className="relative gap-4 overflow-hidden py-5">
      <div className="absolute inset-x-0 top-0 h-1 bg-linear-to-r from-cyan-400 via-blue-500 to-violet-500" />
      <CardHeader>
        {/* The right padding keeps the title clear of the dialog close button. */}
        <div className="flex items-start gap-3 pr-4">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-linear-to-br from-cyan-400/20 via-blue-500/20 to-violet-500/20 text-blue-500 ring-1 ring-blue-500/20">
            <BookOpen className="size-5" />
          </div>
          <div className="min-w-0 space-y-1.5">
            <CardTitle className="line-clamp-2 leading-snug">
              {course.course}
            </CardTitle>
            <CardDescription className="line-clamp-3">
              {course.goal}
            </CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex flex-wrap gap-2">
          <Badge className="border-cyan-500/30 bg-cyan-500/10 text-cyan-600 dark:text-cyan-300">
            {course.level}
          </Badge>
          <Badge className="border-violet-500/30 bg-violet-500/10 text-violet-600 dark:text-violet-300">
            {course.depth}
          </Badge>
          <Badge variant="outline">{course.language}</Badge>
        </div>

        <dl className="text-muted-foreground grid grid-cols-3 gap-2 text-xs">
          <Stat
            icon={<Layers />}
            value={course.modules.length}
            label={t('courses.stats.modules')}
          />
          <Stat
            icon={<BookOpen />}
            value={lessons.length}
            label={t('courses.stats.lessons')}
          />
          <Stat
            icon={<Dumbbell />}
            value={exercise_sets.length}
            label={t('courses.stats.exercises')}
          />
        </dl>

        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-xs">
            <span className="text-muted-foreground flex items-center gap-1">
              <CircleCheck className="size-3.5" />
              {t('courses.topicsCompleted', {
                completed: progress.completedTopics,
                total: progress.totalTopics,
              })}
            </span>
            <span className="font-semibold">{progress.percent}%</span>
          </div>
          <ProgressBar percent={progress.percent} />
        </div>

        <p className="text-muted-foreground flex items-center gap-1 text-xs">
          <Calendar className="size-3.5" />
          {t('course.created', {
            date: dateFormatter(course.created, i18n.language),
          })}
        </p>

        <Button asChild className="w-full">
          <Link to={coursePath(course.slug)}>{t('courses.open')}</Link>
        </Button>
      </CardContent>
    </Card>
  );
}

function Stat({
  icon,
  value,
  label,
}: {
  icon: React.ReactNode;
  value: number;
  label: string;
}) {
  return (
    <div className="bg-muted/50 flex flex-col items-center gap-0.5 rounded-lg px-2 py-2 text-center [&>svg]:size-4 [&>svg]:text-blue-500">
      {icon}
      <dd className="text-foreground text-sm font-semibold">{value}</dd>
      <dt>{label}</dt>
    </div>
  );
}
