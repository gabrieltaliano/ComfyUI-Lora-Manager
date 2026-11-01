import { describe, it, expect, vi } from 'vitest';
import { moveScheduleRange, createScheduleSlider } from '../../../web/comfyui/loras_widget_components.js';

describe('moveScheduleRange', () => {
  it('snaps handles to 5% and keeps start before end', () => {
    expect(moveScheduleRange({ start: 20, end: 30 }, 'start', 2)).toEqual({ start: 20, end: 30 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'start', 3)).toEqual({ start: 25, end: 30 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'start', 40)).toEqual({ start: 25, end: 30 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'end', -40)).toEqual({ start: 20, end: 25 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'end', 200)).toEqual({ start: 20, end: 100 });
  });

  it('moves the whole range without changing its width or leaving 0-100', () => {
    expect(moveScheduleRange({ start: 20, end: 30 }, 'move', 12)).toEqual({ start: 30, end: 40 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'move', -50)).toEqual({ start: 0, end: 10 });
    expect(moveScheduleRange({ start: 20, end: 30 }, 'move', 90)).toEqual({ start: 90, end: 100 });
  });
});

describe('createScheduleSlider', () => {
  it('commits keyboard steps on a handle', () => {
    const onCommit = vi.fn();
    const slider = createScheduleSlider(20, 30, onCommit);
    const [startHandle] = slider.querySelectorAll('.lm-schedule-handle');

    startHandle.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true }));

    expect(onCommit).toHaveBeenCalledWith(15, 30);
    expect(slider.querySelector('.lm-schedule-readout').textContent).toBe('15–30%');
  });
});
