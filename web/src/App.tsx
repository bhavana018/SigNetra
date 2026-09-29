import React, { useCallback, useEffect, useState } from 'react';
import { AppFrame } from './components/AppFrame';
import { HomePage } from './pages/HomePage';
import { AnalysingPage } from './pages/AnalysingPage';
import { ResultPage } from './pages/ResultPage';

type Route =
  | { name: 'home' }
  | { name: 'job'; id: string }
  | { name: 'result'; id: string; tab: 'summary' | 'evidence' | 'expert' };

function parse(hash: string): Route {
  const m = hash.replace(/^#\/?/, '').split('/');
  if (m[0] === 'job' && m[1]) return { name: 'job', id: m[1] };
  if (m[0] === 'result' && m[1]) {
    const t = m[2] === 'evidence' || m[2] === 'expert' ? m[2] : 'summary';
    return { name: 'result', id: m[1], tab: t };
  }
  return { name: 'home' };
}

export const App: React.FC = () => {
  const [route, setRoute] = useState<Route>(() => parse(window.location.hash));
  useEffect(() => {
    const on = () => setRoute(parse(window.location.hash));
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  const go = useCallback((h: string) => { window.location.hash = h; }, []);
  const openResult = useCallback((id: string) => go(`/result/${id}`), [go]);

  return (
    <AppFrame activeNav="Analyse" classificationMarking="UNCLASSIFIED · DEMO DATA" caseId="CASE-SIH26147" analyst="NTRO Analyst">
      {route.name === 'home' && <HomePage onJob={(id) => go(`/job/${id}`)} onOpen={openResult} />}
      {route.name === 'job' && <AnalysingPage jobId={route.id} onDone={openResult} onHome={() => go('/')} />}
      {route.name === 'result' && (
        <ResultPage jobId={route.id} tab={route.tab} onTab={(t) => go(`/result/${route.id}/${t}`)} onHome={() => go('/')} />
      )}
    </AppFrame>
  );
};

export default App;
