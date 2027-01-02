import { useRef, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useParams } from 'react-router-dom'
import { AlertTriangle, ArrowLeft, CheckCircle2, FileSpreadsheet, Upload, UserPlus } from 'lucide-react'
import { api } from '../api/client'
import type { ImportPreview, ImportReport } from '../types'
import { CANONICAL_FIELDS, FIELD_LABELS } from '../types'

export default function CampaignDetail() {
  const { id } = useParams()
  const campaignId = Number(id)
  const qc = useQueryClient()
  const fileInput = useRef<HTMLInputElement>(null)

  const [preview, setPreview] = useState<ImportPreview | null>(null)
  const [mapping, setMapping] = useState<Record<string, string | null>>({})
  const [report, setReport] = useState<ImportReport | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [showManual, setShowManual] = useState(false)
  const [manual, setManual] = useState({ company_name: '', email: '', website: '', industry: '', contact_person: '', country: '' })
  const [manualError, setManualError] = useState<string | null>(null)

  const campaign = useQuery({
    queryKey: ['campaign', campaignId],
    queryFn: () => api.campaigns().then((list) => list.find((c) => c.id === campaignId) ?? null),
    enabled: Number.isFinite(campaignId),
  })

  const contacts = useQuery({
    queryKey: ['contacts', campaignId],
    queryFn: () => api.contacts(campaignId),
    enabled: Number.isFinite(campaignId),
  })

  const upload = useMutation({
    mutationFn: (file: File) => api.previewImport(file),
    onSuccess: (data) => {
      setPreview(data)
      setMapping(data.suggested_mapping)
      setReport(null)
      setError(null)
    },
    onError: (err: unknown) => {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Upload failed.'
      setError(String(detail))
    },
  })

  const confirm = useMutation({
    mutationFn: () =>
      api.confirmImport({
        campaign_id: campaignId,
        filename: preview!.filename,
        mapping,
        selected_rows: null,
        skip_duplicates: true,
      }),
    onSuccess: (data) => {
      setReport(data)
      qc.invalidateQueries({ queryKey: ['contacts', campaignId] })
      qc.invalidateQueries({ queryKey: ['overview'] })
      qc.invalidateQueries({ queryKey: ['campaigns'] })
    },
    onError: (err: unknown) => {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Import failed.'
      setError(String(detail))
    },
  })

  const addContact = useMutation({
    mutationFn: () =>
      api.createContact(campaignId, {
        company_name: manual.company_name || undefined,
        email: manual.email || undefined,
        website: manual.website || undefined,
        industry: manual.industry || undefined,
        contact_person: manual.contact_person || undefined,
        country: manual.country || undefined,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['contacts', campaignId] })
      qc.invalidateQueries({ queryKey: ['overview'] })
      qc.invalidateQueries({ queryKey: ['campaigns'] })
      setManual({ company_name: '', email: '', website: '', industry: '', contact_person: '', country: '' })
      setManualError(null)
    },
    onError: (err: unknown) => {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Could not add contact.'
      setManualError(String(detail))
    },
  })

  if (campaign.isLoading) return <p className="text-ivory/60">Loading…</p>
  if (!campaign.data) {
    return (
      <div className="card p-6">
        Campaign not found. <Link className="text-gold" to="/campaigns">Back to campaigns</Link>
      </div>
    )
  }

  return (
    <div>
      <Link to="/campaigns" className="mb-4 inline-flex items-center gap-1 text-sm text-ivory/50 hover:text-gold">
        <ArrowLeft size={14} /> Campaigns
      </Link>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">{campaign.data.name}</h1>
        {campaign.data.description && <p className="mt-1 text-sm text-ivory/60">{campaign.data.description}</p>}
      </header>

      {/* Upload */}
      <section className="card mb-6 p-5">
        <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
          <Upload size={16} className="text-gold" /> Import contacts from Excel / CSV
        </h2>
        <p className="mt-1 text-xs text-ivory/50">
          Supported: .xlsx, .xls, .csv · max 10 MB. Columns are mapped automatically; you can adjust before importing.
        </p>
        <div className="mt-4 flex items-center gap-3">
          <input
            ref={fileInput}
            type="file"
            accept=".xlsx,.xls,.csv"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) {
                setPreview(null)
                setReport(null)
                setError(null)
                upload.mutate(file)
              }
              e.target.value = ''
            }}
          />
          <button className="btn-primary" onClick={() => fileInput.current?.click()} disabled={upload.isPending}>
            <FileSpreadsheet size={16} /> {upload.isPending ? 'Reading…' : 'Choose file'}
          </button>
          {error && (
            <span className="flex items-center gap-1 text-sm text-red-400">
              <AlertTriangle size={14} /> {error}
            </span>
          )}
        </div>
      </section>

      {/* Preview */}
      {preview && (
        <section className="card mb-6 p-5">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-ivory/80">
              Preview — {preview.total_rows} rows
              {preview.sheet_name ? ` · sheet “${preview.sheet_name}”` : ''}
            </h2>
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="badge bg-teal/20 text-teal-light">{preview.valid_rows} valid emails</span>
              {preview.empty_rows > 0 && <span className="badge bg-midnight-600 text-ivory/60">{preview.empty_rows} empty</span>}
              {preview.invalid_email_rows.length > 0 && <span className="badge bg-red-500/20 text-red-300">{preview.invalid_email_rows.length} invalid email</span>}
              {preview.duplicate_email_rows.length > 0 && <span className="badge bg-gold/20 text-gold">{preview.duplicate_email_rows.length} dup emails</span>}
              {preview.missing_website_rows.length > 0 && <span className="badge bg-midnight-600 text-ivory/60">{preview.missing_website_rows.length} no website</span>}
            </div>
          </div>

          {/* Column mapping */}
          <div className="mb-4 rounded-md border border-midnight-600 p-3">
            <p className="mb-2 text-xs font-medium text-ivory/60">Column mapping (auto-detected — adjust if needed)</p>
            <div className="grid gap-2 md:grid-cols-2">
              {CANONICAL_FIELDS.map((field) => (
                <label key={field} className="flex items-center gap-2 text-xs text-ivory/70">
                  <span className="w-36 shrink-0">{FIELD_LABELS[field]}</span>
                  <select
                    className="input !py-1"
                    value={mapping[field] ?? ''}
                    onChange={(e) =>
                      setMapping((m) => ({ ...m, [field]: e.target.value || null }))
                    }
                  >
                    <option value="">— not mapped —</option>
                    {preview.headers.map((h) => (
                      <option key={h} value={h}>{h}</option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
          </div>

          {/* Data table */}
          <div className="max-h-72 overflow-auto rounded-md border border-midnight-600">
            <table className="table w-full text-xs">
              <thead className="sticky top-0 bg-midnight-800">
                <tr>
                  <th>Row</th>
                  {preview.headers.map((h) => (
                    <th key={h}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {preview.rows.slice(0, 100).map((row) => {
                  const rowNumber = row['_row_number'] as unknown as number
                  const bad = preview.invalid_email_rows.includes(rowNumber) || preview.duplicate_email_rows.includes(rowNumber)
                  return (
                    <tr key={rowNumber} className={`border-b border-midnight-700 ${bad ? 'bg-red-500/5' : ''}`}>
                      <td className="text-ivory/40">{rowNumber}</td>
                      {preview.headers.map((h) => (
                        <td key={h}>{row[h] ?? <span className="text-ivory/25">—</span>}</td>
                      ))}
                    </tr>
                  )
                })}
              </tbody>
            </table>
            {preview.rows.length > 100 && (
              <div className="px-3 py-2 text-xs text-ivory/40">Showing first 100 of {preview.rows.length} rows…</div>
            )}
          </div>

          {/* Issues */}
          {preview.issues.length > 0 && (
            <details className="mt-3">
              <summary className="cursor-pointer text-xs font-medium text-gold">
                {preview.issues.length} issue(s) found (rows are never silently dropped)
              </summary>
              <ul className="mt-2 max-h-40 space-y-1 overflow-auto text-xs text-ivory/60">
                {preview.issues.slice(0, 100).map((issue, i) => (
                  <li key={i}>Row {issue.row}: {issue.message}</li>
                ))}
              </ul>
            </details>
          )}

          <div className="mt-4 flex items-center gap-3">
            <button className="btn-primary" onClick={() => confirm.mutate()} disabled={confirm.isPending}>
              <CheckCircle2 size={16} /> {confirm.isPending ? 'Importing…' : 'Import contacts'}
            </button>
            <button className="btn-ghost" onClick={() => setPreview(null)}>Discard</button>
          </div>
        </section>
      )}

      {/* Report */}
      {report && (
        <section className="card mb-6 border-teal/40 p-5">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-teal-light">
            <CheckCircle2 size={16} /> Import complete — {report.imported} contacts imported
          </h2>
          <div className="mt-2 grid gap-1 text-sm text-ivory/70 md:grid-cols-2">
            <span>Imported: {report.imported}</span>
            <span>Skipped empty rows: {report.skipped_empty}</span>
            <span>Skipped duplicate emails: {report.skipped_duplicate_email}</span>
            <span>Skipped duplicate companies: {report.skipped_duplicate_company}</span>
          </div>
          {report.issues.length > 0 && (
            <details className="mt-2">
              <summary className="cursor-pointer text-xs font-medium text-gold">{report.issues.length} note(s)</summary>
              <ul className="mt-2 max-h-40 space-y-1 overflow-auto text-xs text-ivory/60">
                {report.issues.map((issue, i) => (
                  <li key={i}>Row {issue.row}: {issue.message}</li>
                ))}
              </ul>
            </details>
          )}
        </section>
      )}

      {/* Contacts table */}
      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-ivory/80">
            Contacts ({contacts.data?.length ?? 0})
          </h2>
          <button className="btn-ghost !py-1 text-xs" onClick={() => setShowManual((v) => !v)}>
            <UserPlus size={13} /> {showManual ? 'Close' : 'Add contact manually'}
          </button>
        </div>

        {showManual && (
          <form
            className="card mb-4 space-y-3 p-4"
            onSubmit={(e) => {
              e.preventDefault()
              if (manual.company_name.trim() || manual.email.trim()) addContact.mutate()
              else setManualError('Enter at least a company name or an email address.')
            }}
          >
            <p className="text-xs text-ivory/50">
              For manual testing — adds one contact to this campaign without an Excel file.
            </p>
            <div className="grid gap-3 md:grid-cols-3">
              <input className="input" placeholder="Company name *" value={manual.company_name}
                onChange={(e) => setManual((m) => ({ ...m, company_name: e.target.value }))} />
              <input className="input" placeholder="Email address" value={manual.email}
                onChange={(e) => setManual((m) => ({ ...m, email: e.target.value }))} />
              <input className="input" placeholder="Website" value={manual.website}
                onChange={(e) => setManual((m) => ({ ...m, website: e.target.value }))} />
              <input className="input" placeholder="Industry" value={manual.industry}
                onChange={(e) => setManual((m) => ({ ...m, industry: e.target.value }))} />
              <input className="input" placeholder="Contact person" value={manual.contact_person}
                onChange={(e) => setManual((m) => ({ ...m, contact_person: e.target.value }))} />
              <input className="input" placeholder="Country" value={manual.country}
                onChange={(e) => setManual((m) => ({ ...m, country: e.target.value }))} />
            </div>
            <div className="flex items-center gap-3">
              <button type="submit" className="btn-primary !py-1.5 text-xs" disabled={addContact.isPending}>
                {addContact.isPending ? 'Adding…' : 'Add contact'}
              </button>
              {manualError && <span className="text-xs text-red-400">{manualError}</span>}
            </div>
          </form>
        )}
        {!contacts.data?.length ? (
          <div className="card p-8 text-center text-sm text-ivory/50">
            No contacts yet. Import an Excel or CSV file above.
          </div>
        ) : (
          <div className="overflow-hidden card">
            <table className="table w-full">
              <thead className="border-b border-midnight-600">
                <tr>
                  <th>Row</th>
                  <th>Company</th>
                  <th>Email</th>
                  <th>Website</th>
                  <th>Industry</th>
                  <th>Issues</th>
                </tr>
              </thead>
              <tbody>
                {contacts.data.map((c) => (
                  <tr key={c.id} className="border-b border-midnight-700 last:border-0">
                    <td className="text-ivory/40">{c.source_row}</td>
                    <td>{c.company_name ?? <span className="text-ivory/30">—</span>}</td>
                    <td>
                      <span className={c.email_valid ? '' : 'text-red-400'}>{c.email ?? '—'}</span>
                      {!c.email_valid && c.email && <span className="ml-1 text-xs text-red-400">invalid</span>}
                    </td>
                    <td className="text-ivory/60">{c.website ?? '—'}</td>
                    <td className="text-ivory/60">{c.industry ?? '—'}</td>
                    <td>
                      {c.issues?.length ? (
                        <span className="badge bg-gold/20 text-gold">{c.issues.join(', ')}</span>
                      ) : (
                        <span className="text-ivory/30">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
