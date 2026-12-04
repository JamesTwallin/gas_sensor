// Recorded CSVs: tick one or more and share them (two or more go as one zip) to
// get them onto a computer, show one on the map, or delete one.

import { useCallback, useEffect, useState } from 'react';
import { Alert, Modal, Pressable, useWindowDimensions } from 'react-native';
import type { AppController, UiState } from '../controller';
import type { HeatMode } from '../core/heatmap';
import type { SurveyFile } from '../services/recorder';
import { Btn, H2, Hint } from './components';
import { fmtSize, fmtWhen } from './format';
import { SurveyMap } from './SurveyMap';
import { Box, Text } from './restyle';
import type { Theme } from './theme';

// The inline map takes a share of the screen rather than a fixed height, so the
// top of the Surveys list always peeks out under it. Drags on the map pan the
// map, so the list showing is the main cue that the page scrolls.
const MAP_HEIGHT = 380;
const MAP_SCREEN_SHARE = 0.38;

export function SurveysScreen({
  state,
  controller,
  theme,
}: {
  state: UiState;
  controller: AppController;
  theme: Theme;
}) {
  const [files, setFiles] = useState<SurveyFile[] | null>(null);
  const { height: windowHeight } = useWindowDimensions();
  const inlineMapHeight = Math.min(MAP_HEIGHT, Math.round(windowHeight * MAP_SCREEN_SHARE));
  const points = controller.trackPoints();
  const [heatMode, setHeatMode] = useState<HeatMode>('spikes');
  const [fullMap, setFullMap] = useState(false);
  /** The surveys ticked for sharing. Every row is always tickable. */
  const [selected, setSelected] = useState<Set<string>>(() => new Set());
  const trackLen = points.length;
  const shown = state.shownSurvey;
  const fail = (e: unknown) => controller.toast(`Failed: ${e instanceof Error ? e.message : String(e)}`);

  const refresh = useCallback(async () => {
    setFiles(await controller.listSurveys());
  }, [controller]);

  // The map wants a position even before anything is connected.
  useEffect(() => {
    controller.startGps();
  }, [controller]);

  // Re-read after every flush, so the size of the file being recorded moves.
  useEffect(() => {
    void refresh();
  }, [refresh, state.recRows, state.recFileName]);

  const toggle = (name: string) =>
    setSelected((cur) => {
      const next = new Set(cur);
      if (next.has(name)) next.delete(name);
      else next.add(name);
      return next;
    });

  // Only names still in the list count (a ticked survey may since have been deleted).
  const ticked = (files ?? []).map((f) => f.name).filter((n) => selected.has(n));
  const allTicked = !!files && files.length > 0 && ticked.length === files.length;

  const onShareSelected = async () => {
    if (!ticked.length) return;
    try {
      // In list order (newest first), not in the order they were ticked.
      await controller.shareSurveys(ticked);
      setSelected(new Set());
    } catch (e) {
      fail(e);
    }
  };

  const onShow = async (name: string | null) => {
    try {
      await controller.showSurvey(name);
    } catch (e) {
      fail(e);
    }
  };


  const onDelete = (name: string) => {
    Alert.alert('Delete survey', `Delete ${name}? This cannot be undone.`, [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          try {
            await controller.deleteSurvey(name);
            await refresh();
          } catch (e) {
            fail(e);
          }
        },
      },
    ]);
  };

  return (
    <Box>
      <H2>Survey map</H2>
      <Hint>
        {shown
          ? `Showing ${shown}.`
          : state.recording
            ? 'Live heatmap of this recording. Switch between the raw reading and spikes, and tap a square to read it.'
            : trackLen
              ? 'The last recording. Tap Record to start a new trace.'
              : 'Tap Record and the route you walk is drawn here as you go.'}
      </Hint>
      {shown && (
        <Box flexDirection="row" marginTop="xs">
          <Btn
            theme={theme}
            title={state.recording ? 'Back to this recording' : 'Back to live map'}
            onPress={() => void onShow(null)}
          />
        </Box>
      )}
      <Box marginTop="s" marginBottom="l">
        <SurveyMap
          key={shown ?? 'live'}
          state={state}
          points={points}
          theme={theme}
          height={inlineMapHeight}
          mode={heatMode}
          onModeChange={setHeatMode}
          onToggleFullscreen={() => setFullMap(true)}
          fitHere={!shown}
        />
        <Modal
          visible={fullMap}
          animationType="fade"
          statusBarTranslucent
          navigationBarTranslucent
          onRequestClose={() => setFullMap(false)}
        >
          <SurveyMap
            state={state}
            points={points}
            theme={theme}
            height={MAP_HEIGHT}
            mode={heatMode}
            onModeChange={setHeatMode}
            fullscreen
            onToggleFullscreen={() => setFullMap(false)}
            fitHere={!shown}
          />
        </Modal>
      </Box>
      <H2>Surveys</H2>
      <Hint>
        Stored in app storage. Tap surveys to tick them, then share to get them onto a computer: one goes as its CSV,
        two or more as one zip file.
      </Hint>
      <Box flexDirection="row" marginTop="s" gap="s" flexWrap="wrap">
        <Btn
          theme={theme}
          title={ticked.length ? `Share ${ticked.length} selected` : 'Share selected'}
          disabled={!ticked.length}
          onPress={() => void onShareSelected()}
        />
        <Btn
          theme={theme}
          title={allTicked ? 'Select none' : 'Select all'}
          disabled={!files?.length}
          onPress={() => setSelected(allTicked ? new Set() : new Set((files ?? []).map((f) => f.name)))}
        />
      </Box>
      {files === null && <Hint>Loading…</Hint>}
      {files !== null && files.length === 0 && <Hint>No surveys yet. Connect, then tap Record.</Hint>}
      <Box gap="s" marginTop="s">
        {files?.map((f) => {
          const active = f.name === state.recFileName;
          const on = selected.has(f.name);
          return (
            <Pressable
              key={f.name}
              onPress={() => toggle(f.name)}
              accessibilityRole="checkbox"
              accessibilityState={{ checked: on }}
            >
              <Box
                borderRadius="m"
                borderWidth={on ? 2 : 1}
                padding="m"
                gap="xs"
                style={{ backgroundColor: theme.surface, borderColor: on ? theme.good : theme.border }}
              >
                <Text variant="rowTitle">
                  {on ? '\u2611 ' : '\u2610 '}
                  {f.name}
                  {active ? ' · recording' : ''}
                  {f.name === shown ? ' · on map' : ''}
                </Text>
                <Text variant="rowMeta">
                  {fmtSize(f.size)}
                  {f.mtime ? ` · ${fmtWhen(f.mtime)}` : ''}
                </Text>
                {!active ? (
                  <Box flexDirection="row" gap="s" marginTop="xs" flexWrap="wrap">
                    {f.name !== shown && !active && (
                      <Btn theme={theme} title="Show on map" onPress={() => void onShow(f.name)} />
                    )}
                    {!active && <Btn theme={theme} title="Delete" variant="danger" onPress={() => onDelete(f.name)} />}
                  </Box>
                ) : null}
              </Box>
            </Pressable>
          );
        })}
      </Box>
    </Box>
  );
}
