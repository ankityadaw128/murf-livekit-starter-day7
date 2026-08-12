'use client';

import { useEffect, useState } from 'react';
import { useTheme } from 'next-themes';
import { AnimatePresence, motion } from 'motion/react';
import { useAgent, useSessionContext } from '@livekit/components-react';
import type { AppConfig } from '@/app-config';
import { AgentSessionView_01 } from '@/components/agents-ui/blocks/agent-session-view-01';
import { type AgentDisplayState, AgentStatusBanner } from '@/components/app/agent-status-banner';
import { HealthWelcomeView } from '@/components/app/health-welcome-view';

const MotionWelcomeView = motion.create(HealthWelcomeView);
const MotionSessionView = motion.create(AgentSessionView_01);

const VIEW_MOTION_PROPS = {
  variants: {
    visible: { opacity: 1 },
    hidden: { opacity: 0 },
  },
  initial: 'hidden',
  animate: 'visible',
  exit: 'hidden',
  transition: { duration: 0.4, ease: 'easeOut' },
};

function formatDuration(seconds: number): string {
  if (!seconds || seconds <= 0) return '00:05';
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  if (mins === 0) {
    return `${secs} sec`;
  }
  return `${mins} min ${secs} sec`;
}

interface ViewControllerProps {
  appConfig: AppConfig;
}

export function ViewController({ appConfig }: ViewControllerProps) {
  const { isConnected, connectionState, start } = useSessionContext();
  const { state: agentState } = useAgent();
  const { resolvedTheme } = useTheme();

  // Track if user has connected at least once to determine "Call Ended" state vs "Ready" state
  const [hasConnectedOnce, setHasConnectedOnce] = useState(false);
  const [connectStartTime, setConnectStartTime] = useState<number | null>(null);
  const [lastCallDuration, setLastCallDuration] = useState<string | null>(null);

  useEffect(() => {
    if (isConnected) {
      setHasConnectedOnce(true);
      setConnectStartTime((prev) => (prev === null ? Date.now() : prev));
    } else if (connectStartTime !== null) {
      const elapsedSeconds = Math.max(1, Math.round((Date.now() - connectStartTime) / 1000));
      setLastCallDuration(formatDuration(elapsedSeconds));
      setConnectStartTime(null);
    }
  }, [isConnected, connectStartTime]);

  // Compute active agent state for banner display
  const getActiveDisplayState = (): AgentDisplayState => {
    if (!isConnected) {
      if (connectionState === 'connecting') return 'connecting';
      return hasConnectedOnce ? 'ended' : 'ready';
    }

    if (agentState === 'listening') return 'listening';
    if (agentState === 'speaking') return 'speaking';
    if (agentState === 'thinking') return 'thinking';
    if (agentState === 'connecting' || agentState === 'initializing') return 'connecting';

    return 'listening';
  };

  const currentDisplayState = getActiveDisplayState();

  return (
    <AnimatePresence mode="wait">
      {/* Ready View & Call Ended View (State 1 & State 5) */}
      {!isConnected && (
        <MotionWelcomeView
          key="welcome"
          {...VIEW_MOTION_PROPS}
          startButtonText={appConfig.startButtonText || 'Connect to Saarthi Health AI'}
          onStartCall={start}
          isCallEnded={hasConnectedOnce}
          onRestartCall={start}
          callDuration={lastCallDuration || undefined}
        />
      )}

      {/* Active Session View (State 2: Connecting, State 3: Listening, State 4: Speaking) */}
      {isConnected && (
        <div className="bg-background fixed inset-0 z-10 flex flex-col">
          {/* Top Status Banner highlighting Agent State & Speaker */}
          <div className="pointer-events-none absolute top-4 right-0 left-0 z-50 flex justify-center">
            <AgentStatusBanner
              state={currentDisplayState}
              className="bg-background/90 border-border/60 pointer-events-auto rounded-2xl border shadow-lg backdrop-blur-md"
            />
          </div>

          <MotionSessionView
            key="session-view"
            {...VIEW_MOTION_PROPS}
            supportsChatInput={appConfig.supportsChatInput}
            supportsVideoInput={appConfig.supportsVideoInput}
            supportsScreenShare={appConfig.supportsScreenShare}
            isPreConnectBufferEnabled={appConfig.isPreConnectBufferEnabled}
            audioVisualizerType={appConfig.audioVisualizerType}
            audioVisualizerColor={
              resolvedTheme === 'dark'
                ? appConfig.audioVisualizerColorDark
                : appConfig.audioVisualizerColor
            }
            audioVisualizerColorShift={appConfig.audioVisualizerColorShift}
            audioVisualizerBarCount={appConfig.audioVisualizerBarCount}
            audioVisualizerGridRowCount={appConfig.audioVisualizerGridRowCount}
            audioVisualizerGridColumnCount={appConfig.audioVisualizerGridColumnCount}
            audioVisualizerRadialBarCount={appConfig.audioVisualizerRadialBarCount}
            audioVisualizerRadialRadius={appConfig.audioVisualizerRadialRadius}
            audioVisualizerWaveLineWidth={appConfig.audioVisualizerWaveLineWidth}
            className="fixed inset-0"
          />
        </div>
      )}
    </AnimatePresence>
  );
}
