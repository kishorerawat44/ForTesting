export interface Health {
  status: string
  version: string
  database: string
  warnings: string[]
}

export interface OverviewStats {
  total_contacts: number
  researched_companies: number
  generated_emails: number
  pending_approvals: number
  approved_emails: number
  emails_sent: number
  failed_emails: number
  replies_received: number
  campaigns: number
  campaigns_active: number
}

export interface Campaign {
  id: number
  name: string
  description: string | null
  objective: string | null
  target_industry: string | null
  selected_services: string[] | null
  email_tone: string | null
  status: string
  created_at: string
  updated_at: string | null
  contact_count: number
  stats: Record<string, number>
}

export interface Contact {
  id: number
  campaign_id: number
  source_row: number
  company_name: string | null
  email: string | null
  website: string | null
  industry: string | null
  contact_person: string | null
  country: string | null
  additional_info: string | null
  email_valid: boolean
  issues: string[] | null
  is_duplicate_email: boolean
  is_duplicate_company: boolean
  is_selected: boolean
  created_at: string
  research_status: string | null
}

export interface ImportIssue {
  row: number
  code: string
  message: string
}

export interface ImportPreview {
  filename: string
  sheet_name: string | null
  headers: string[]
  header_row: number | null
  suggested_mapping: Record<string, string | null>
  rows: Record<string, string | null>[]
  total_rows: number
  valid_rows: number
  empty_rows: number
  duplicate_email_rows: number[]
  duplicate_company_rows: number[]
  missing_website_rows: number[]
  invalid_email_rows: number[]
  issues: ImportIssue[]
  statistics: Record<string, number>
}

export interface ImportReport {
  campaign_id: number
  imported: number
  skipped_empty: number
  skipped_invalid_email: number
  skipped_duplicate_email: number
  skipped_duplicate_company: number
  skipped_unselected: number
  contacts: number[]
  issues: ImportIssue[]
}

export const CANONICAL_FIELDS = [
  'company_name',
  'email',
  'website',
  'industry',
  'contact_person',
  'country',
  'additional_info',
] as const

export const FIELD_LABELS: Record<string, string> = {
  company_name: 'Company Name',
  email: 'Email Address',
  website: 'Website',
  industry: 'Industry',
  contact_person: 'Contact Person',
  country: 'Country',
  additional_info: 'Additional Information',
}
