import React from 'react';
import { AppFrame } from './components/AppFrame';
import { HomePage } from './pages/HomePage';

export const App: React.FC = () => {
  return (
    <AppFrame
      activeNav="Analyse"
      classificationMarking="UNCLASSIFIED · DEMO DATA"
      caseId="CASE-SIH26147"
      analyst="NTRO Analyst"
    >
      <HomePage />
    </AppFrame>
  );
};

export default App;
