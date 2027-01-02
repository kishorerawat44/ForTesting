import axios from 'axios'
import type { Campaign, Contact, Health, ImportPreview, ImportReport, OverviewStats } from '../types'

const http = axios.create({ baseURL: '/api', timeout: 30000 })

export const api = {
  health: () => http.get<Health>('/health').then((r) => r.data),
  overview: () => http.get<OverviewStats>('/overview').then((r) => r.data),

  campaigns: () => http.get<Campaign[]>('/campaigns').then((r) => r.data),
  createCampaign: (payload: Partial<Campaign> & { name: string }) =>
    http.post<Campaign>('/campaigns', payload).then((r) => r.data),
  updateCampaign: (id: number, payload: Partial<Campaign>) =>
    http.patch<Campaign>(`/campaigns/${id}`, payload).then((r) => r.data),
  setCampaignStatus: (id: number, status: string) =>
    http.post<Campaign>(`/campaigns/${id}/status`, { status }).then((r) => r.data),
  deleteCampaign: (id: number) => http.delete(`/campaigns/${id}`).then(() => undefined),

  contacts: (campaignId: number) =>
    http.get<Contact[]>(`/campaigns/${campaignId}/contacts`).then((r) => r.data),
  updateContact: (id: number, payload: Partial<Contact>) =>
    http.patch<Contact>(`/contacts/${id}`, payload).then((r) => r.data),
  setContactSelection: (contactIds: number[], isSelected: boolean) =>
    http.post('/contacts/selection', { contact_ids: contactIds, is_selected: isSelected }).then((r) => r.data),
  createContact: (
    campaignId: number,
    payload: {
      company_name?: string
      email?: string
      website?: string
      industry?: string
      contact_person?: string
      country?: string
      additional_info?: string
    },
  ) => http.post<Contact>(`/campaigns/${campaignId}/contacts`, payload).then((r) => r.data),

  previewImport: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return http
      .post<ImportPreview>('/imports/preview', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data)
  },
  confirmImport: (payload: {
    campaign_id: number
    filename: string
    mapping: Record<string, string | null>
    selected_rows: number[] | null
    skip_duplicates: boolean
  }) => http.post<ImportReport>('/imports/confirm', payload).then((r) => r.data),

  knowledgeBase: () =>
    http.get<{ path: string; content: string }>('/knowledge-base').then((r) => r.data),
  saveKnowledgeBase: (content: string) =>
    http.put<{ path: string; bytes: number }>('/knowledge-base', { content }).then((r) => r.data),

  settings: () => http.get('/settings').then((r) => r.data),
}
