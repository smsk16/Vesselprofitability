"""Builds data.json for the dashboard from the CSV files, and extracts the MindPact header logo.
Run:  python build_data.py
"""
import base64, csv, json, os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
KEEP = {
    'vessels': ('ves', 'vessel_id vessel_name asset_class dwt gross_tonnage daily_opex_actual_usd'),
    'parties': ('pty', 'party_id party_name party_type country payment_terms_days'),
    'charter_parties': ('cp', 'cp_id cp_date cp_form charter_type freight_basis currency worldscale_flat_rate worldscale_points lumpsum_amount rate_per_mt hire_per_day commission_pct laytime_allowed_hours demurrage_rate_per_day freight_payment_terms'),
    'voyages': ('voy', 'voyage_id voyage_number vessel_id cp_id charterer_id charter_type load_port discharge_port cargo bl_quantity_mt start_date end_date voyage_days gross_freight_usd commission_usd bunker_cost_usd port_cost_usd other_cost_usd demurrage_usd voyage_result_usd tce_usd_per_day status'),
    'invoices': ('inv', 'invoice_id invoice_date due_date voyage_id customer_id charge_type description currency amount exchange_rate amount_usd credited_amount received_amount outstanding_amount status'),
    'debit_notes': ('dn', 'debit_note_id debit_note_date due_date invoice_id voyage_id customer_id reason description currency amount exchange_rate amount_usd received_amount outstanding_amount status'),
    'credit_notes': ('cn', 'credit_note_id credit_note_date credit_note_type reference_id reason currency amount exchange_rate amount_usd'),
    'receipts': ('rct', 'receipt_id receipt_date applied_to_type applied_to_id currency amount exchange_rate amount_usd fx_gain_loss_usd bank_reference days_from_due'),
    'purchase_orders': ('po', 'po_id po_date voyage_id vendor_id cost_category description port currency estimate_amount amount exchange_rate amount_usd credited_amount paid_amount outstanding_amount status'),
    'payments': ('pay', 'payment_id payment_date po_id payment_type currency amount exchange_rate amount_usd fx_gain_loss_usd bank_reference approved_by'),
}
def conv(v):
    if v == '':
        return None
    if re.fullmatch(r'-?\d+', v):
        return int(v)
    if re.fullmatch(r'-?\d*\.\d+(e-?\d+)?', v):
        return float(v)
    return v

lines, counts = [], {}
for table, (tag, cols) in KEEP.items():
    with open(os.path.join(SRC, table + '.csv'), encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            rec = {'t': tag}
            rec.update({c: conv(row[c]) for c in cols.split()})
            lines.append(json.dumps(rec, separators=(',', ':'), ensure_ascii=False))
            counts[tag] = counts.get(tag, 0) + 1
with open(os.path.join(HERE, 'data.json'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('[\n' + ',\n'.join(lines) + '\n]\n')
print('data.json', os.path.getsize(os.path.join(HERE, 'data.json')), counts)

# MindPact logo from the header of the house white paper
doc = os.path.join(os.path.dirname(SRC), 'MindPact - Database Design for AI-Driven Enterprise Applications - White Paper.docx')
z = zipfile.ZipFile(doc)
target = re.search(r'Target="(media/[^"]+)"', z.read('word/_rels/header1.xml.rels').decode()).group(1)
logo = 'data:image/png;base64,' + base64.b64encode(z.read('word/' + target)).decode()

# One self-contained page: the data and the logo go inside index.html, so it opens anywhere,
# including straight from disk, with no second file to fetch.
page = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
data = '[' + ','.join(lines).replace('</', '<\/') + ']'
page = page.replace('__LOGO__', logo).replace('__DATA__', data)
with open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8', newline='') as f:
    f.write(page)
print('index.html', os.path.getsize(os.path.join(HERE, 'index.html')))
