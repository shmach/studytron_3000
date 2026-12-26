import { ChevronDown, ListFilter } from 'lucide-react';
import { useTranslation } from 'react-i18next';

import {
  COURSE_STATUS_FILTERS,
  type CourseStatusFilter,
} from '@app/lib/courseSearch';
import { Button } from '@ui/components/ui/Button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuRadioGroup,
  DropdownMenuRadioItem,
  DropdownMenuTrigger,
} from '@ui/components/ui/DropdownMenu';

/** The line above the course list: how many courses are shown and the status filter. */
export function CourseListToolbar({
  count,
  status,
  onStatusChange,
}: {
  count: number;
  status: CourseStatusFilter;
  onStatusChange: (status: CourseStatusFilter) => void;
}) {
  const { t } = useTranslation();
  const statusLabel = t(`courses.filter.${status}` as const);

  return (
    <div className="mb-2 flex shrink-0 items-center justify-between gap-4">
      {/* A live region, so a screen reader hears the new total after a search or filter. */}
      <p role="status" className="text-muted-foreground pl-1 text-sm">
        {t('courses.count', { count })}
      </p>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button
            variant="ghost"
            size="sm"
            aria-label={t('courses.filter.label', { filter: statusLabel })}
          >
            <ListFilter />
            {statusLabel}
            <ChevronDown />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuRadioGroup
            value={status}
            onValueChange={(value) =>
              onStatusChange(value as CourseStatusFilter)
            }
          >
            {COURSE_STATUS_FILTERS.map((option) => (
              <DropdownMenuRadioItem key={option} value={option}>
                {t(`courses.filter.${option}` as const)}
              </DropdownMenuRadioItem>
            ))}
          </DropdownMenuRadioGroup>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  );
}
