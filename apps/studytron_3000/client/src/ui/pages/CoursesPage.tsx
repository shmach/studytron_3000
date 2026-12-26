import { useTranslation } from 'react-i18next';

import { ErrorState } from '@ui/components/ErrorState';
import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@ui/components/ui/Card';
import { Skeleton } from '@ui/components/ui/Skeleton';
import { useCourses } from '@app/hooks/courses/useCourses';
import { useEffect, useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { Button } from '@ui/components/ui/Button';
import { useQueryClient } from '@tanstack/react-query';
import { useCreateCourse } from '@app/hooks/courses/useCreateCourse';
import { useCourseJob } from '@app/hooks/jobs/useCourseJob';
import { courseKeys } from '@app/api/queries';
import { Input } from '@ui/components/ui/Input';
import { useDebounce } from '@app/hooks/useDebounce';
import { filterCourses } from '@app/lib/courseSearch';
import { CourseListItem } from '@ui/components/CourseListItem';
import { JobsPanel } from '@ui/components/JobsPanel';
import { CourseQuestionnaireDialog } from '@ui/components/CourseQuestionnaireDialog';

export function CoursesPage() {
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const { data, isPending, isError, error, refetch } = useCourses();
  const { mutateAsync: createCourse } = useCreateCourse();
  const [isDialogOpen, setIsDialogOpen] = useState(false);

  const [search, setSearch] = useState<string>('');
  const debouncedSearch = useDebounce(search);
  const [jobId, setJobId] = useState<string | null>(null);
  const { data: job } = useCourseJob(jobId);

  useEffect(() => {
    if (!job) return;

    if (job.status === 'done') {
      // Void is used to "fire and forget" - not need to await a promise that we don't need to.
      void queryClient.invalidateQueries({ queryKey: courseKeys.list() });
      setJobId(null);
    } else if (job.status === 'error') {
      setJobId(null);
      // TODO: Show error on screen
    }
  }, [job, queryClient]);

  async function handleQuestionnaireSubmit(formattedPrompt: string) {
    if (jobId) return;
    try {
      const created = await createCourse(formattedPrompt);
      setJobId(created.id);
    } catch (error) {
      console.error(error);
    }
  }

  const filteredCourses = useMemo(
    () => filterCourses(data ?? [], debouncedSearch),
    [data, debouncedSearch],
  );

  return (
    <div className="min-h-full w-full space-y-6 flex flex-col gap-8 grow justify-center items-center">
      <h1 className="sr-only">{t('courses.heading')}</h1>
      {/* Gradient border: see .gradient-border in index.css. */}
      <div className="gradient-border min-w-full bg-transparent dark:bg-input/30 shadow-sm py-2 px-4 rounded-lg flex justify-center items-center m-0">
        <Search />
        <div className="relative w-full">
          <Input
            aria-label={t('courses.heading')}
            className="bg-transparent dark:bg-transparent border-none focus-visible:ring-0 shadow-none font-medium"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {/* ::placeholder can't use background-clip, so the gradient placeholder is an overlay. */}
          {search === '' && (
            <span
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 left-3 flex items-center truncate bg-linear-to-r from-cyan-400 via-blue-500 to-violet-500 bg-clip-text text-base font-bold text-transparent"
            >
              {t('courses.heading')}
            </span>
          )}
        </div>
      </div>

      <JobsPanel />

      <div className="w-full flex flex-col">
        {isPending && <CourseListSkeleton />}
        {isError && <ErrorState error={error} onRetry={() => void refetch()} />}

        {!isPending &&
          !isError &&
          filteredCourses &&
          filteredCourses.length === 0 && (
            <Card className="flex flex-col items-center justify-center gap-4 w-full">
              <CardHeader className="w-full flex flex-col gap-2 justify-center items-center">
                <CardTitle className="text-center">
                  {t('courses.notFoundTitle')}
                </CardTitle>
                <CardDescription className="text-center">
                  {t('courses.notFoundDescription')}
                </CardDescription>
              </CardHeader>
              <CourseQuestionnaireDialog
                topic={search}
                onSubmit={(formattedPrompt) =>
                  void handleQuestionnaireSubmit(formattedPrompt)
                }
                open={isDialogOpen}
                setOpenDialog={setIsDialogOpen}
              >
                <Button className="w-fit">
                  {t('courses.createAbout', { topic: debouncedSearch })}
                </Button>
              </CourseQuestionnaireDialog>
            </Card>
          )}

        {filteredCourses && filteredCourses.length > 0 && (
          <ul className="divide-y overflow-hidden rounded-lg border">
            {filteredCourses?.map((bundle) => (
              <li key={bundle.course.slug}>
                <CourseListItem bundle={bundle} />
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function CourseListSkeleton() {
  return (
    <div className="divide-y overflow-hidden rounded-lg border">
      {Array.from({ length: 5 }, (_, index) => (
        <div
          key={index}
          className="flex items-center justify-between gap-4 px-4 py-3"
        >
          <Skeleton className="h-6 w-1/2" />
          <Skeleton className="h-5 w-10" />
        </div>
      ))}
    </div>
  );
}
