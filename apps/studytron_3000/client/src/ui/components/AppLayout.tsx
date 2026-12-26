import { useCallback, useState } from 'react';
import { ArrowLeft, Settings } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link, Outlet, ScrollRestoration, useMatch } from 'react-router';

import type { Job } from '@app/api/client';
import { useJobsWatcher } from '@app/hooks/jobs/useJobsWatcher';
import logoUrl from '/assets/logo.png';
import { AppFooter } from '@ui/components/AppFooter';
import { LanguageSelector } from '@ui/components/LanguageSelector';
import {
  PendingStatusDialog,
  type PendingDecisionItem,
} from '@ui/components/PendingStatusDialog';
import { ThemeSelector } from '@ui/components/ThemeSelector';
import { Button } from '@ui/components/ui/Button';
import { Toaster } from '@ui/components/ui/Sonner';

export function AppLayout() {
  const { t } = useTranslation();
  const lesson = useMatch('/courses/:slug/topics/:topicId');
  const exercises = useMatch('/courses/:slug/topics/:topicId/exercises');
  const [pendingDecisions, setPendingDecisions] = useState<
    PendingDecisionItem[]
  >([]);

  const queuePendingDecisions = useCallback((job: Job) => {
    if (!job.slug) return;
    const slug = job.slug;
    setPendingDecisions((current) => [
      ...current,
      ...job.pending_decisions.map((decision) => ({
        key: `${job.id}:${decision.topic_id}`,
        slug,
        topicId: decision.topic_id,
        title: decision.title,
      })),
    ]);
  }, []);

  useJobsWatcher({ onPendingDecisions: queuePendingDecisions });

  return (
    <div className="min-h-svh bg-background flex flex-col justify-center">
      <header className="gradient-line-bottom sticky top-0 z-40 bg-background">
        <div className="mx-auto flex h-14 max-w-5xl items-center gap-2 px-4">
          <Link to="/" className="flex items-center gap-2 font-semibold">
            <img src={logoUrl} alt="StudyTRON 3000" className="h-8 w-auto" />
            {!lesson && !exercises && (
              <span
                aria-hidden="true"
                className="hidden md:block font-brand text-sm tracking-wide"
              >
                Study
                <span className="bg-linear-to-r from-cyan-400 via-blue-500 to-violet-500 bg-clip-text text-transparent">
                  TRON
                </span>{' '}
                <span className="text-muted-foreground">3000</span>
              </span>
            )}
          </Link>
          {lesson?.params.slug && (
            <Button asChild variant="ghost" size="sm">
              <Link
                to={`/courses/${encodeURIComponent(lesson.params.slug)}`}
                aria-label={t('lesson.backToCourse')}
              >
                <ArrowLeft />
                <span className="hidden sm:inline">
                  {t('lesson.backToCourse')}
                </span>
              </Link>
            </Button>
          )}
          <div className="ml-auto flex items-center gap-1">
            <LanguageSelector />
            <ThemeSelector />
            <Button
              asChild
              variant="ghost"
              size="icon"
              aria-label={t('settings.open')}
            >
              <Link to={'/settings'}>
                <Settings />
              </Link>
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-5xl grow flex-col px-4 pt-8 pb-20">
        <Outlet />
      </main>
      {!lesson && !exercises && <AppFooter />}
      <ScrollRestoration />
      <Toaster />
      <PendingStatusDialog
        items={pendingDecisions}
        onResolve={(key) =>
          setPendingDecisions((current) =>
            key === null ? [] : current.filter((item) => item.key !== key),
          )
        }
      />
    </div>
  );
}
