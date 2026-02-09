import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@/tests/utils/test-utils';
import LoadingSkeleton from '@/components/LoadingSkeleton';

describe('LoadingSkeleton Component', () => {
  it('should render skeleton elements', () => {
    const { container } = render(<LoadingSkeleton />);

    // Check for skeleton container
    expect(container.querySelector('.animate-pulse-slow')).toBeInTheDocument();
  });

  it('should have proper styling classes', () => {
    const { container } = render(<LoadingSkeleton />);

    const skeleton = container.firstChild;
    expect(skeleton).toHaveClass('bg-white');
    expect(skeleton).toHaveClass('dark:bg-gray-800');
    expect(skeleton).toHaveClass('rounded-2xl');
    expect(skeleton).toHaveClass('animate-pulse-slow');
  });

  it('should render multiple skeleton elements', () => {
    const { container } = render(
      <>
        <LoadingSkeleton />
        <LoadingSkeleton />
        <LoadingSkeleton />
      </>
    );

    const skeletons = container.querySelectorAll('.animate-pulse-slow');
    expect(skeletons).toHaveLength(3);
  });
});
