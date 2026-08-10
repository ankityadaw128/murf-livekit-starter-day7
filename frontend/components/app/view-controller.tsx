'use client';

import { useState, useEffect } from 'react';
import { useTheme } from 'next-themes';
import { AnimatePresence, motion } from 'motion/react';
import { useSessionContext, useAgent } from '@livekit/components-react';
import type { AppConfig } from '@/app-config';
import { AgentSessionView_01 } from '@/components/agents-ui/blocks/agent-session-view-01';
import { FinancialWelcomeView } from '@/components/app/financial-welcome-view';
import { AgentStatusBanner, type AgentDisplayState } from '@/components/app/agent-status-banner';

const MotionWelcomeView = motion.create(FinancialWelcomeView);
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

interface ViewControllerProps {
  appConfig: AppConfig;
}

export function ViewController({ appConfig }: ViewControllerProps) {
  const { isConnected, connectionState, start } = useSessionContext();
  const { state: agentState } = useAgent();
  const { resolvedTheme } = useTheme();

  // Track if user has connected at least once to determine "Call Ended" state vs "Ready" state
  const [hasConnectedOnce, setHasConnectedOnce] = useState(false);

  useEffect(() => {
    if (isConnected) {
      setHasConnectedOnce(true);
    }
  }, [isConnected]);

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
          startButtonText={appConfig.startButtonText || 'Connect to Financial Advisor'}
          onStartCall={start}
          isCallEnded={hasConnectedOnce}
          onRestartCall={start}
        />
      )}

      {/* Active Session View (State 2: Connecting, State 3: Listening, State 4: Speaking) */}
      {isConnected && (
        <div className="fixed inset-0 z-10 flex flex-col bg-background">
          {/* Top Status Banner highlighting Agent State & Speaker */}
          <div className="absolute top-4 left-0 right-0 z-50 pointer-events-none flex justify-center">
            <AgentStatusBanner
              state={currentDisplayState}
              className="bg-background/90 backdrop-blur-md border border-border/60 shadow-lg rounded-2xl pointer-events-auto"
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
