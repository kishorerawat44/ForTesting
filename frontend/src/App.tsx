import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Overview from './pages/Overview'
import Campaigns from './pages/Campaigns'
import CampaignDetail from './pages/CampaignDetail'
import Contacts from './pages/Contacts'
import KnowledgeBase from './pages/KnowledgeBase'
import AISettings from './pages/AISettings'
import AIPlayground from './pages/AIPlayground'
import Placeholder from './pages/Placeholder'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Overview />} />
        <Route path="/contacts" element={<Contacts />} />
        <Route path="/research" element={<Placeholder title="Research" phase="Phase 3" description="Company research agent, website extraction and source tracking arrive in Phase 3." />} />
        <Route path="/campaigns" element={<Campaigns />} />
        <Route path="/campaigns/:id" element={<CampaignDetail />} />
        <Route path="/approvals" element={<Placeholder title="Email Approvals" phase="Phase 5" description="The mandatory human approval dashboard arrives in Phase 5. No email can be sent without explicit approval." />} />
        <Route path="/sent" element={<Placeholder title="Sent Emails" phase="Phase 5" description="Sending logs and delivery results arrive in Phase 5." />} />
        <Route path="/replies" element={<Placeholder title="Replies" phase="Phase 6" description="IMAP reply detection arrives in Phase 6." />} />
        <Route path="/analytics" element={<Placeholder title="Analytics" phase="Phase 6" description="Campaign analytics and reports arrive in Phase 6." />} />
        <Route path="/knowledge-base" element={<KnowledgeBase />} />
        <Route path="/ai-settings" element={<AISettings />} />
        <Route path="/playground" element={<AIPlayground />} />
        <Route path="/smtp-settings" element={<Placeholder title="SMTP Settings" phase="Phase 5" description="Hostinger SMTP configuration and test tools arrive in Phase 5." />} />
        <Route path="/settings" element={<Placeholder title="Application Settings" phase="Phase 2+" description="Application settings are added incrementally in later phases." />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
