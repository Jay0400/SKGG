import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import GraphExplorer from './pages/GraphExplorer';
import TicketData from './pages/TicketData';
import DiagnosticAssistant from './pages/DiagnosticAssistant';
import SelfServiceGuide from './pages/SelfServiceGuide';
import InquiryHub from './pages/InquiryHub';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="graph" element={<GraphExplorer />} />
          <Route path="data" element={<TicketData />} />
          <Route path="diagnostic" element={<DiagnosticAssistant />} />
          <Route path="inquiries" element={<InquiryHub />} />
          <Route path="issue/:issueId" element={<SelfServiceGuide />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
