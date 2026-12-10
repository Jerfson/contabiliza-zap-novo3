const CATEGORY_LABELS = {
  maquininha: 'Maquininha',
  imposto: 'Impostos',
  aviso: 'Aviso Avulso'
};

let state = {
  clients: [],
  templates: [],
  rules: [],
  authMode: 'login'
};

function showAuthScreen({ initialized }) {
  state.authMode = initialized ? 'login' : 'setup';
  document.getElementById('app-layout').classList.add('hidden');
  document.getElementById('auth-view').classList.remove('hidden');
  document.getElementById('auth-error').textContent = '';
  document.getElementById('auth-form').reset();

  if (initialized) {
    document.getElementById('auth-title').textContent = 'Entrar no ContabilizaZap';
    document.getElementById('auth-subtitle').textContent = 'Informe o usuário e a senha do escritório para continuar.';
    document.getElementById('auth-submit-btn').textContent = 'Entrar';
    document.getElementById('auth-password').autocomplete = 'current-password';
  } else {
    document.getElementById('auth-title').textContent = 'Configuração Inicial';
    document.getElementById('auth-subtitle').textContent = 'Primeiro acesso detectado. Cadastre o usuário e a senha de administrador.';
    document.getElementById('auth-submit-btn').textContent = 'Criar Acesso e Entrar';
    document.getElementById('auth-password').autocomplete = 'new-password';
  }
}

function showAppScreen(username) {
  document.getElementById('auth-view').classList.add('hidden');
  document.getElementById('app-layout').classList.remove('hidden');
  document.getElementById('auth-user-label').textContent = username ? `Conectado: ${username}` : '';
}

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  const data = await res.json();
  if (res.status === 401 && !url.startsWith('/api/auth/')) {
    showAuthScreen({ initialized: true });
  }
  if (!res.ok) throw new Error(data.error || 'Erro na requisição');
  return data;
}

function showToast(message, isError = false) {
  const el = document.getElementById('toast');
  el.textContent = message;
  el.classList.toggle('error', isError);
  el.classList.remove('hidden');
  setTimeout(() => el.classList.add('hidden'), 3500);
}

function esc(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function formatTime(iso) {
  if (!iso) return '';
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return '';
  return dt.toLocaleTimeString('pt-BR', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

function renderLogsTable(logs) {
  if (!logs.length) return '<p class="subtitle">Nenhum disparo registrado.</p>';
  return `
    <table>
      <thead>
        <tr>
          <th>Cliente</th>
          <th>Categoria</th>
          <th>Mensagem</th>
          <th>Status</th>
          <th>Ação</th>
        </tr>
      </thead>
      <tbody>
        ${logs.map((l) => `
          <tr>
            <td><strong>${esc(l.client_name)}</strong><br><small>${esc(l.client_company || l.client_whatsapp)}</small></td>
            <td><span class="badge badge-teal">${esc(CATEGORY_LABELS[l.category] || l.category || '-')}</span><br><small>${esc(l.competence || '')}${l.sent_at ? ` · ${esc(formatTime(l.sent_at))}` : ''}</small></td>
            <td>${esc(l.rendered_message)}</td>
            <td>
              <span class="badge ${l.status === 'enviado' ? 'badge-green' : 'badge-red'}">${esc(l.status)}</span>
              ${Number(l.retry_count || 0) > 0 ? `<small class="subtitle"> (${Number(l.retry_count)}x)</small>` : ''}
              ${l.error_message ? `<br><small style="color:var(--danger)">${esc(l.error_message)}</small>` : ''}
            </td>
            <td style="display:flex;gap:6px;flex-wrap:wrap">
              ${l.whatsapp_link ? `<a class="btn btn-ghost btn-sm" href="${esc(l.whatsapp_link)}" target="_blank" rel="noopener">Abrir WhatsApp</a>` : ''}
              ${l.status === 'falhou' ? `<button type="button" class="btn btn-primary btn-sm" data-retry-log="${l.id}">Reenviar</button>` : ''}
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

async function loadDashboard() {
  const days = document.getElementById('cert-alert-days')?.value || 30;
  const data = await api(`/api/dashboard?days=${days}`);
  document.getElementById('dashboard-stats').innerHTML = `
    <div class="stat-card"><small>Clientes ativos</small><strong>${data.activeClients} / ${data.totalClients}</strong></div>
    <div class="stat-card"><small>Regras automáticas ativas</small><strong>${data.activeRules}</strong></div>
    <div class="stat-card"><small>Envios (${esc(data.competence)})</small><strong>${data.sentThisMonth}</strong></div>
    <div class="stat-card"><small>Certificados em alerta</small><strong>${data.certAlertsCount}</strong></div>
  `;

  const alertsEl = document.getElementById('dashboard-cert-alerts');
  const notifyAllBtn = document.getElementById('btn-notify-all-certs');
  notifyAllBtn.classList.toggle('hidden', data.certAlertsCount === 0);

  if (!data.certAlerts.length) {
    alertsEl.innerHTML = `<p class="subtitle">Nenhum certificado A1 vencido ou vencendo nos próximos ${data.certAlertDays} dias.</p>`;
  } else {
    const urgencyLabel = { vencido: 'Vencido', critico: 'Crítico', atencao: 'Atenção' };
    const urgencyClass = { vencido: 'badge-red', critico: 'badge-warn', atencao: 'badge-teal' };
    alertsEl.innerHTML = `
      <table>
        <thead><tr><th>Cliente</th><th>CNPJ/CPF</th><th>Validade</th><th>Urgência</th><th>Ação</th></tr></thead>
        <tbody>
          ${data.certAlerts.map((a) => `
            <tr>
              <td><strong>${esc(a.name)}</strong><br><small>${esc(a.company || '-')}</small></td>
              <td>${esc(a.document || '-')}</td>
              <td>${esc(a.cert_valid_until)}<br><small>${a.daysRemaining < 0 ? `${Math.abs(a.daysRemaining)}d atrás` : `em ${a.daysRemaining}d`}</small></td>
              <td><span class="badge ${urgencyClass[a.urgency]}">${urgencyLabel[a.urgency]}</span></td>
              <td><button class="btn btn-primary btn-sm" data-notify-cert="${a.id}">Avisar Renovação</button></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    `;
  }

  document.getElementById('dashboard-recent').innerHTML = renderLogsTable(data.recentLogs);
}

async function loadClients() {
  const search = document.getElementById('filter-client-search').value;
  const status = document.getElementById('filter-client-status').value;
  const tag = document.getElementById('filter-client-tag').value;
  const params = new URLSearchParams({ search, status, tag });
  state.clients = await api(`/api/clients?${params}`);

  const container = document.getElementById('clients-list');
  const totalEl = document.getElementById('clients-total');
  if (totalEl) {
    totalEl.innerHTML = `Total de clientes: <strong>${state.clients.length}</strong>`;
  }
  if (!state.clients.length) {
    container.innerHTML = '<p class="subtitle">Nenhum cliente encontrado.</p>';
    return;
  }

  container.innerHTML = `
    <table>
      <thead>
        <tr><th>Nome / Empresa</th><th>CNPJ/CPF / Cert. A1</th><th>WhatsApp</th><th>Tags</th><th>Status</th><th>Ações</th></tr>
      </thead>
      <tbody>
        ${state.clients.map((c) => `
          <tr>
            <td><strong>${esc(c.name)}</strong><br><small>${esc(c.company || '-')}</small></td>
            <td>${esc(c.document || '-')}${c.cert_valid_until ? `<br><small>Val: ${esc(c.cert_valid_until)}</small>` : ''}</td>
            <td>${esc(c.whatsapp || '-')}</td>
            <td>${c.tags.map((t) => `<span class="badge">${esc(t)}</span>`).join(' ') || '-'}</td>
            <td><span class="badge ${c.active ? 'badge-green' : 'badge-red'}">${c.active ? 'Ativo' : 'Inativo'}</span></td>
            <td class="inline-actions">
              <button class="btn btn-ghost btn-sm" data-edit-client="${c.id}">Editar</button>
              <button class="btn btn-danger btn-sm" data-del-client="${c.id}">${c.active ? 'Inativar/Excluir' : 'Excluir'}</button>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

async function loadTemplates() {
  state.templates = await api('/api/templates');
  const container = document.getElementById('templates-list');
  container.innerHTML = state.templates.map((t) => `
    <div class="card" style="margin-bottom:0.75rem;">
      <div class="inline-actions" style="justify-content:space-between;">
        <strong>${esc(t.title)}</strong>
        <span class="badge badge-teal">${CATEGORY_LABELS[t.category] || t.category}</span>
      </div>
      <p style="font-size:0.88rem; white-space:pre-wrap;">${esc(t.body)}</p>
      <div class="inline-actions">
        <button class="btn btn-ghost btn-sm" data-edit-tpl="${t.id}">Editar</button>
        <button class="btn btn-danger btn-sm" data-del-tpl="${t.id}">Excluir</button>
      </div>
    </div>
  `).join('');

  // Atualiza selects de automação e aviso avulso
  const optionsHtml = state.templates.map((t) => `<option value="${t.id}">${esc(t.title)} (${CATEGORY_LABELS[t.category]})</option>`).join('');
  document.getElementById('rule-template').innerHTML = optionsHtml;
  document.getElementById('adhoc-template').innerHTML = `<option value="">-- Texto livre --</option>${optionsHtml}`;
}

async function updateTemplatePreview() {
  const body = document.getElementById('tpl-body').value;
  const res = await api('/api/templates/preview', {
    method: 'POST',
    body: JSON.stringify({
      body,
      vars: {
        nome: 'João Silva',
        empresa: 'Mercado Central',
        competencia: '11/2026',
        vencimento: '20/11/2026',
        tipo: CATEGORY_LABELS[document.getElementById('tpl-category').value]
      }
    })
  });
  document.getElementById('tpl-preview').textContent = res.text || '(vazio)';
}

async function loadRules() {
  state.rules = await api('/api/rules');
  const cfg = await api('/api/settings');
  document.getElementById('cfg-cert-auto-enabled').checked = Boolean(cfg.cert_auto_enabled);
  document.getElementById('cfg-cert-auto-milestones').value = (cfg.cert_auto_milestones || [30, 15, 7, 0]).join(', ');
  document.getElementById('cert-auto-result').textContent = '';

  const container = document.getElementById('rules-list');
  if (!state.rules.length) {
    container.innerHTML = '<p class="subtitle">Nenhuma regra configurada.</p>';
    return;
  }
  container.innerHTML = `
    <table>
      <thead><tr><th>Regra</th><th>Dia / Horário</th><th>Tag</th><th>Status</th><th>Ações</th></tr></thead>
      <tbody>
        ${state.rules.map((r) => `
          <tr>
            <td><strong>${esc(r.name)}</strong><br><small>${esc(r.template_title)}</small></td>
            <td>Dia ${r.day_of_month} às ${esc(r.send_time || '00:00')}</td>
            <td>${r.target_tag ? `<span class="badge">${esc(r.target_tag)}</span>` : 'Todos ativos'}</td>
            <td><span class="badge ${r.active ? 'badge-green' : 'badge-red'}">${r.active ? 'Ativa' : 'Pausada'}</span></td>
            <td class="inline-actions">
              <button class="btn btn-ghost btn-sm" data-toggle-rule="${r.id}">${r.active ? 'Pausar' : 'Ativar'}</button>
              <button class="btn btn-danger btn-sm" data-del-rule="${r.id}">Excluir</button>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

async function loadAdHocForm() {
  const activeClients = await api('/api/clients?status=active');
  document.getElementById('adhoc-clients-checklist').innerHTML = activeClients.map((c) => `
    <label class="checkbox-row" style="font-weight:400;">
      <input type="checkbox" class="adhoc-client-cb" value="${c.id}" />
      ${esc(c.name)} ${c.company ? `(${esc(c.company)})` : ''} — <small>${c.tags.join(', ')}</small>
    </label>
  `).join('') || '<small>Nenhum cliente ativo.</small>';

  const now = new Date();
  const compInput = document.getElementById('adhoc-competence');
  if (!compInput.value) {
    compInput.value = `${String(now.getMonth() + 1).padStart(2, '0')}/${now.getFullYear()}`;
  }
  updateAdHocPreview(activeClients[0]);
  syncAdHocBatchStatus().catch(() => {});
}

async function updateAdHocPreview(sampleClient) {
  const body = document.getElementById('adhoc-body').value;
  const res = await api('/api/templates/preview', {
    method: 'POST',
    body: JSON.stringify({
      body,
      vars: {
        nome: sampleClient?.name || 'Cliente Exemplo',
        empresa: sampleClient?.company || 'Empresa Exemplo',
        competencia: document.getElementById('adhoc-competence').value || '11/2026',
        vencimento: document.getElementById('adhoc-vencimento').value || '',
        tipo: CATEGORY_LABELS[document.getElementById('adhoc-category').value]
      }
    })
  });
  document.getElementById('adhoc-preview').textContent = res.text || '(digite uma mensagem)';
}

async function loadHistory() {
  const clientSelect = document.getElementById('filter-log-client');
  const selectedClient = clientSelect.value;
  if (!state.clients.length) {
    state.clients = await api('/api/clients');
  }
  clientSelect.innerHTML = `<option value="">Todos os clientes</option>${state.clients.map((c) => (
    `<option value="${c.id}">${esc(c.name)}${c.company ? ` (${esc(c.company)})` : ''}</option>`
  )).join('')}`;
  clientSelect.value = selectedClient;

  const params = new URLSearchParams({
    clientId: clientSelect.value,
    category: document.getElementById('filter-log-category').value,
    status: document.getElementById('filter-log-status').value,
    competence: document.getElementById('filter-log-competence').value,
    from: document.getElementById('filter-log-from').value,
    to: document.getElementById('filter-log-to').value
  });
  const logs = await api(`/api/logs?${params}`);
  document.getElementById('history-list').innerHTML = renderLogsTable(logs);
  const retryAllBtn = document.getElementById('btn-retry-failed-logs');
  if (retryAllBtn) {
    retryAllBtn.classList.toggle('hidden', !logs.some((l) => l.status === 'falhou'));
  }
}

let receiptsLoading = false;

async function loadReceipts() {
  if (receiptsLoading) return;
  receiptsLoading = true;
  try {
    const compInput = document.getElementById('receipts-competence');
    if (!compInput.value) {
      const now = new Date();
      compInput.value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
    }
    const params = new URLSearchParams({
      competence: compInput.value,
      status: document.getElementById('receipts-status').value,
      tag: document.getElementById('receipts-tag').value.trim(),
      q: document.getElementById('receipts-search').value.trim()
    });
    const data = await api(`/api/receipts?${params}`);
    document.getElementById('receipts-summary').innerHTML = `
      <div class="stat-card"><small>Clientes ativos</small><strong>${data.summary.total}</strong></div>
      <div class="stat-card"><small>Em conferência (${esc(data.competence)})</small><strong>${data.summary.in_review || 0}</strong></div>
      <div class="stat-card"><small>Recebidos (${esc(data.competence)})</small><strong>${data.summary.received}</strong></div>
      <div class="stat-card"><small>Pendentes (${esc(data.competence)})</small><strong>${data.summary.pending}</strong></div>
    `;

  const listEl = document.getElementById('receipts-list');
  if (!data.items.length) {
    listEl.innerHTML = '<p class="subtitle">Nenhum cliente encontrado para os filtros aplicados.</p>';
    return;
  }

  const statusBadge = (st) => {
    if (st === 'received') return '<span class="badge badge-green">Recebido</span>';
    if (st === 'in_review') return '<span class="badge badge-teal">Em conferência</span>';
    return '<span class="badge badge-warn">Pendente</span>';
  };

  const actionButtons = (item) => {
    if (item.status === 'received') {
      return `<button type="button" class="btn btn-ghost btn-sm" data-unmark-receipt="${item.client_id}">Desmarcar</button>`;
    }
    if (item.status === 'in_review') {
      return `
        <button type="button" class="btn btn-primary btn-sm" data-approve-receipt="${item.client_id}">Aprovar</button>
        <button type="button" class="btn btn-ghost btn-sm" data-reject-receipt="${item.client_id}">Rejeitar</button>
        <button type="button" class="btn btn-danger btn-sm" data-reject-notify-receipt="${item.client_id}">Rejeitar e avisar</button>
      `;
    }
    return `<button type="button" class="btn btn-primary btn-sm" data-mark-receipt="${item.client_id}">Marcar recebido</button>`;
  };

  listEl.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Cliente</th>
          <th>Tags</th>
          <th>Status</th>
          <th>Observação</th>
          <th>Ação</th>
        </tr>
      </thead>
      <tbody>
        ${data.items.map((item) => `
          <tr>
            <td><strong>${esc(item.name)}</strong><br><small>${esc(item.company || item.whatsapp)}</small></td>
            <td>${item.tags.map((t) => `<span class="badge badge-teal">${esc(t)}</span>`).join(' ')}</td>
            <td>${statusBadge(item.status)}</td>
            <td>${item.notes ? esc(item.notes) : '<small class="subtitle">-</small>'}</td>
            <td style="display:flex;gap:6px;flex-wrap:wrap">${actionButtons(item)}</td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
  } finally {
    receiptsLoading = false;
  }
}

setInterval(() => {
  const tab = document.getElementById('tab-receipts');
  if (tab && tab.classList.contains('active') && !document.hidden) {
    loadReceipts().catch(() => {});
  }
}, 5000);

function switchTab(tab) {
  document.querySelectorAll('.nav-btn').forEach((b) => b.classList.toggle('active', b.dataset.tab === tab));
  document.querySelectorAll('.tab-panel').forEach((p) => p.classList.toggle('active', p.id === `tab-${tab}`));

  if (tab === 'dashboard') loadDashboard();
  if (tab === 'clients') loadClients();
  if (tab === 'templates') loadTemplates().then(updateTemplatePreview);
  if (tab === 'automations') loadTemplates().then(loadRules);
  if (tab === 'send') loadTemplates().then(loadAdHocForm);
  if (tab === 'receipts') loadReceipts();
  if (tab === 'history') loadHistory();
  if (tab === 'settings') loadSettings();
}

// Eventos de navegação
document.getElementById('main-nav').addEventListener('click', (e) => {
  if (e.target.matches('.nav-btn')) switchTab(e.target.dataset.tab);
});

// Processar regras no Dashboard
document.getElementById('btn-run-rules').addEventListener('click', async () => {
  try {
    const dayVal = document.getElementById('run-day-input').value;
    const res = await api('/api/dispatch/run-rules', {
      method: 'POST',
      body: JSON.stringify(dayVal ? { day_of_month: Number(dayVal) } : {})
    });
    showToast(`Processado: ${res.sent} enviados, ${res.skipped} já enviados, ${res.failed} falhas.`);
    loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
});

// Alertas de Certificado A1 no Dashboard
document.getElementById('cert-alert-days').addEventListener('change', loadDashboard);

document.getElementById('dashboard-cert-alerts').addEventListener('click', async (e) => {
  const clientId = e.target.dataset.notifyCert;
  if (!clientId) return;
  try {
    const days = Number(document.getElementById('cert-alert-days').value || 30);
    await api('/api/dispatch/cert-renewal', {
      method: 'POST',
      body: JSON.stringify({ client_ids: [Number(clientId)], days })
    });
    showToast('Lembrete de renovação registrado! Confira o link no Histórico abaixo.');
    loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-notify-all-certs').addEventListener('click', async () => {
  try {
    const days = Number(document.getElementById('cert-alert-days').value || 30);
    const res = await api('/api/dispatch/cert-renewal', {
      method: 'POST',
      body: JSON.stringify({ days })
    });
    showToast(`Lembretes de renovação enviados: ${res.sent} cliente(s).`);
    loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
});

// Configurações / Evolution API / SMTP
async function loadSettings() {
  const cfg = await api('/api/settings');
  document.getElementById('cfg-provider-mode').value = cfg.provider_mode;
  const runtimeModeEl = document.getElementById('cfg-evo-runtime-mode');
  if (runtimeModeEl) runtimeModeEl.value = cfg.evolution_runtime_mode || 'external';
  document.getElementById('cfg-evo-url').value = cfg.evolution_url || '';
  document.getElementById('cfg-evo-instance').value = cfg.evolution_instance || '';
  document.getElementById('cfg-evo-key').value = '';
  document.getElementById('cfg-key-hint').textContent = cfg.has_evolution_api_key
    ? '(chave já configurada — preencha apenas para substituir)'
    : '(nenhuma chave salva)';
  document.getElementById('cfg-webhook-secret').value = '';
  document.getElementById('cfg-webhook-hint').textContent = cfg.has_evolution_webhook_secret
    ? '(token já configurado — deixe vazio para manter)'
    : '(nenhum token salvo)';
  const webhookInput = document.getElementById('cfg-evo-webhook-url');
  if (
    webhookInput &&
    (!webhookInput.value ||
      webhookInput.value.includes('host.docker.internal') ||
      webhookInput.value === 'http://127.0.0.1:3000/api/webhooks/evolution')
  ) {
    webhookInput.value = `${window.location.origin}/api/webhooks/evolution`;
  }
  document.getElementById('cfg-test-result').textContent = '';

  document.getElementById('cfg-adhoc-batch-size').value = cfg.adhoc_batch_size ?? 20;
  document.getElementById('cfg-adhoc-pause-min').value = cfg.adhoc_block_pause_min_seconds ?? 120;
  document.getElementById('cfg-adhoc-pause-max').value = cfg.adhoc_block_pause_max_seconds ?? 180;

  document.getElementById('cfg-smtp-enabled').checked = Boolean(cfg.smtp_enabled);
  document.getElementById('cfg-smtp-host').value = cfg.smtp_host || '';
  document.getElementById('cfg-smtp-port').value = cfg.smtp_port || 587;
  document.getElementById('cfg-smtp-secure').value = cfg.smtp_secure || 'starttls';
  document.getElementById('cfg-smtp-user').value = cfg.smtp_user || '';
  document.getElementById('cfg-smtp-from').value = cfg.smtp_from || '';
  document.getElementById('cfg-smtp-pass').value = '';
  document.getElementById('cfg-smtp-pass-hint').textContent = cfg.has_smtp_password
    ? '(senha já configurada — deixe vazio para manter)'
    : '(nenhuma senha salva)';
  document.getElementById('smtp-test-result').textContent = '';
}

document.getElementById('settings-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/settings', {
      method: 'PUT',
      body: JSON.stringify({
        provider_mode: document.getElementById('cfg-provider-mode').value,
        evolution_runtime_mode: document.getElementById('cfg-evo-runtime-mode')?.value || 'external',
        evolution_url: document.getElementById('cfg-evo-url').value,
        evolution_instance: document.getElementById('cfg-evo-instance').value,
        evolution_api_key: document.getElementById('cfg-evo-key').value,
        evolution_webhook_secret: document.getElementById('cfg-webhook-secret').value,
        adhoc_batch_size: Number(document.getElementById('cfg-adhoc-batch-size').value || 20),
        adhoc_block_pause_min_seconds: Number(document.getElementById('cfg-adhoc-pause-min').value ?? 120),
        adhoc_block_pause_max_seconds: Number(document.getElementById('cfg-adhoc-pause-max').value ?? 180)
      })
    });
    showToast('Configurações salvas!');
    loadSettings();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-test-evolution').addEventListener('click', async () => {
  const out = document.getElementById('cfg-test-result');
  out.textContent = 'Testando conexão...';
  try {
    const res = await api('/api/settings/test-evolution', {
      method: 'POST',
      body: JSON.stringify({
        evolution_url: document.getElementById('cfg-evo-url').value,
        evolution_instance: document.getElementById('cfg-evo-instance').value,
        evolution_api_key: document.getElementById('cfg-evo-key').value,
        evolution_webhook_secret: document.getElementById('cfg-webhook-secret').value,
        adhoc_batch_size: Number(document.getElementById('cfg-adhoc-batch-size').value || 20),
        adhoc_block_pause_min_seconds: Number(document.getElementById('cfg-adhoc-pause-min').value ?? 120),
        adhoc_block_pause_max_seconds: Number(document.getElementById('cfg-adhoc-pause-max').value ?? 180)
      })
    });
    out.textContent = res.message;
    const logoutBtn = document.getElementById('btn-evo-logout');
    if (logoutBtn) logoutBtn.classList.toggle('hidden', !res.ok);
    showToast(res.message, !res.ok);
  } catch (err) {
    out.textContent = err.message;
    showToast(err.message, true);
  }
});

document.getElementById('btn-evo-connect').addEventListener('click', async () => {
  const out = document.getElementById('cfg-test-result');
  const qrBox = document.getElementById('cfg-evo-qr-box');
  const qrImg = document.getElementById('cfg-evo-qr-img');
  const qrMsg = document.getElementById('cfg-evo-qr-msg');
  out.textContent = 'Consultando instância / gerando QR Code...';
  try {
    const res = await api('/api/settings/evolution/connect', {
      method: 'POST',
      body: JSON.stringify({
        evolution_url: document.getElementById('cfg-evo-url').value,
        evolution_instance: document.getElementById('cfg-evo-instance').value,
        evolution_api_key: document.getElementById('cfg-evo-key').value
      })
    });
    out.textContent = res.message;
    document.getElementById('btn-evo-logout').classList.toggle('hidden', res.state !== 'open' && res.state !== 'connecting');
    if (res.qrcode_base64) {
      qrImg.src = res.qrcode_base64.startsWith('data:') ? res.qrcode_base64 : `data:image/png;base64,${res.qrcode_base64}`;
      qrMsg.textContent = res.message || 'Escaneie o QR Code no WhatsApp:';
      qrBox.classList.remove('hidden');
    } else {
      qrBox.classList.add('hidden');
    }
    showToast(res.message, !res.ok);
  } catch (err) {
    qrBox.classList.add('hidden');
    out.textContent = err.message;
    showToast(err.message, true);
  }
});

document.getElementById('btn-evo-logout').addEventListener('click', async () => {
  const out = document.getElementById('cfg-test-result');
  try {
    const res = await api('/api/settings/evolution/logout', {
      method: 'POST',
      body: JSON.stringify({
        evolution_url: document.getElementById('cfg-evo-url').value,
        evolution_instance: document.getElementById('cfg-evo-instance').value,
        evolution_api_key: document.getElementById('cfg-evo-key').value
      })
    });
    out.textContent = res.message;
    document.getElementById('btn-evo-logout').classList.add('hidden');
    document.getElementById('cfg-evo-qr-box').classList.add('hidden');
    showToast(res.message, !res.ok);
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-evo-set-webhook').addEventListener('click', async () => {
  const out = document.getElementById('cfg-evo-webhook-result');
  out.textContent = 'Configurando webhook...';
  try {
    const res = await api('/api/settings/evolution/webhook', {
      method: 'POST',
      body: JSON.stringify({
        evolution_url: document.getElementById('cfg-evo-url').value,
        evolution_instance: document.getElementById('cfg-evo-instance').value,
        evolution_api_key: document.getElementById('cfg-evo-key').value,
        webhook_url: document.getElementById('cfg-evo-webhook-url').value
      })
    });
    out.textContent = res.message;
    showToast(res.message, !res.ok);
  } catch (err) {
    out.textContent = err.message;
    showToast(err.message, true);
  }
});

document.getElementById('smtp-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/settings', {
      method: 'PUT',
      body: JSON.stringify({
        smtp_enabled: document.getElementById('cfg-smtp-enabled').checked,
        smtp_host: document.getElementById('cfg-smtp-host').value,
        smtp_port: Number(document.getElementById('cfg-smtp-port').value || 587),
        smtp_secure: document.getElementById('cfg-smtp-secure').value,
        smtp_user: document.getElementById('cfg-smtp-user').value,
        smtp_password: document.getElementById('cfg-smtp-pass').value,
        smtp_from: document.getElementById('cfg-smtp-from').value
      })
    });
    showToast('Configurações SMTP salvas!');
    loadSettings();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-test-smtp').addEventListener('click', async () => {
  const out = document.getElementById('smtp-test-result');
  out.textContent = 'Testando conexão SMTP...';
  try {
    const res = await api('/api/settings/test-smtp', {
      method: 'POST',
      body: JSON.stringify({
        smtp_host: document.getElementById('cfg-smtp-host').value,
        smtp_port: Number(document.getElementById('cfg-smtp-port').value || 587),
        smtp_secure: document.getElementById('cfg-smtp-secure').value,
        smtp_user: document.getElementById('cfg-smtp-user').value,
        smtp_password: document.getElementById('cfg-smtp-pass').value,
        smtp_from: document.getElementById('cfg-smtp-from').value
      })
    });
    out.textContent = res.message;
    showToast(res.message, !res.ok);
  } catch (err) {
    out.textContent = err.message;
    showToast(err.message, true);
  }
});

// Modal de Cliente
const clientModal = document.getElementById('client-modal');
let clientModalAllowEmptyWhatsapp = false;
function openClientModal(client = null, options = {}) {
  const allowEmptyWhatsapp = Boolean(
    options.allowEmptyWhatsapp || (client && !client.whatsapp && client.cert_valid_until)
  );
  clientModalAllowEmptyWhatsapp = allowEmptyWhatsapp;
  document.getElementById('client-modal-title').textContent = client?.id ? 'Editar Cliente' : 'Novo Cliente';
  document.getElementById('client-id').value = client?.id || '';
  document.getElementById('client-name').value = client?.name || '';
  document.getElementById('client-company').value = client?.company || '';
  const waInput = document.getElementById('client-whatsapp');
  waInput.value = client?.whatsapp || '';
  waInput.required = !allowEmptyWhatsapp;
  const waLabel = document.getElementById('client-whatsapp-label-text');
  if (waLabel) {
    waLabel.textContent = allowEmptyWhatsapp ? 'WhatsApp (com DDD) (opcional)' : 'WhatsApp (com DDD) *';
  }
  document.getElementById('client-email').value = client?.email || '';
  document.getElementById('client-document').value = client?.document || '';
  document.getElementById('client-cert-valid').value = client?.cert_valid_until || '';
  document.getElementById('client-tags').value = client?.tags?.join(', ') || '';
  document.getElementById('client-active').checked = client ? client.active : true;
  clientModal.classList.remove('hidden');
}

document.getElementById('btn-new-client').addEventListener('click', () => openClientModal());
document.getElementById('btn-close-client-modal').addEventListener('click', () => clientModal.classList.add('hidden'));

// Modal Certificado A1
const certModal = document.getElementById('cert-modal');
document.getElementById('btn-cert-a1').addEventListener('click', () => {
  document.getElementById('cert-form').reset();
  certModal.classList.remove('hidden');
});
document.getElementById('btn-close-cert-modal').addEventListener('click', () => certModal.classList.add('hidden'));

document.getElementById('cert-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const file = document.getElementById('cert-file-input').files?.[0];
  const password = document.getElementById('cert-password-input').value;
  if (!file) return;

  try {
    const fileBase64 = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result || '').split(',')[1] || '');
      reader.onerror = () => reject(new Error('Falha ao ler arquivo no navegador.'));
      reader.readAsDataURL(file);
    });

    const certData = await api('/api/clients/parse-certificate', {
      method: 'POST',
      body: JSON.stringify({ fileBase64, password })
    });

    certModal.classList.add('hidden');
    document.getElementById('cert-form').reset();
    openClientModal({
      name: certData.name,
      company: certData.company,
      email: certData.email,
      document: certData.document,
      cert_valid_until: certData.certValidUntil,
      tags: ['certificado-a1'],
      active: true
    }, { allowEmptyWhatsapp: true });
    showToast(certData.expired
      ? 'Certificado lido (atenção: certificado vencido!). Confira os dados e salve (WhatsApp opcional).'
      : 'Certificado A1 lido com sucesso! Confira os dados e salve (WhatsApp opcional).');
  } catch (err) {
    showToast(err.message, true);
  }
});

// Modal Certificados A1 em Lote
const certBatchModal = document.getElementById('cert-batch-modal');
let pendingCertBatchRows = [];

document.getElementById('btn-cert-batch').addEventListener('click', () => {
  pendingCertBatchRows = [];
  document.getElementById('cert-batch-folder').value = '';
  document.getElementById('cert-batch-recursive').checked = true;
  document.getElementById('cert-batch-files').value = '';
  document.getElementById('cert-batch-passwords').value = '';
  document.getElementById('cert-batch-preview-area').classList.add('hidden');
  document.getElementById('btn-cert-batch-commit').classList.add('hidden');
  certBatchModal.classList.remove('hidden');
});

document.getElementById('btn-close-cert-batch-modal').addEventListener('click', () => {
  certBatchModal.classList.add('hidden');
});

document.getElementById('btn-cert-batch-preview').addEventListener('click', async () => {
  const folderPath = document.getElementById('cert-batch-folder').value.trim();
  const recursive = document.getElementById('cert-batch-recursive').checked;
  const files = Array.from(document.getElementById('cert-batch-files').files || [])
    .filter((f) => /\.(pfx|p12)$/i.test(f.name));
  const rawPasswords = document.getElementById('cert-batch-passwords').value;
  const passwords = rawPasswords
    .split(/[\r\n,]+/)
    .map((s) => s.trim())
    .filter(Boolean);

  try {
    let items = [];
    if (!folderPath && files.length > 0) {
      items = await Promise.all(
        files.map(
          (file) =>
            new Promise((resolve, reject) => {
              const reader = new FileReader();
              reader.onload = () =>
                resolve({
                  filename: file.webkitRelativePath || file.name,
                  fileBase64: String(reader.result || '').split(',')[1] || ''
                });
              reader.onerror = () => reject(new Error(`Falha ao ler ${file.name}.`));
              reader.readAsDataURL(file);
            })
        )
      );
    }

    const preview = await api('/api/clients/certificates/batch-preview', {
      method: 'POST',
      body: JSON.stringify({ folderPath, recursive, passwords, items })
    });

    pendingCertBatchRows = preview.rows || [];
    const s = preview.summary || { create: 0, update: 0, skipped: 0, error: 0, total: 0 };
    document.getElementById('cert-batch-summary').innerHTML = `
      <span class="badge badge-green">Novos: ${s.create}</span>
      <span class="badge badge-teal">Atualizações: ${s.update}</span>
      <span class="badge badge-warn">Antigos/Duplicados: ${s.skipped || 0}</span>
      <span class="badge badge-red">Erros: ${s.error}</span>
    `;

    document.getElementById('cert-batch-preview-table').innerHTML = `
      <table>
        <thead>
          <tr><th>Arquivo</th><th>Titular / Empresa</th><th>CNPJ/CPF</th><th>Validade</th><th>Ação</th><th>Detalhes</th></tr>
        </thead>
        <tbody>
          ${pendingCertBatchRows.map((r) => {
            const shortName = String(r.filename || '').split(/[\\/]/).pop() || r.filename;
            const badgeClass = r.action === 'create'
              ? 'badge-green'
              : r.action === 'update'
                ? 'badge-teal'
                : r.action === 'skipped'
                  ? 'badge-warn'
                  : 'badge-red';
            const badgeLabel = r.action === 'create'
              ? 'Criar'
              : r.action === 'update'
                ? 'Atualizar'
                : r.action === 'skipped'
                  ? 'Ignorado'
                  : 'Erro';
            return `
            <tr>
              <td style="max-width:170px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${esc(r.filename)}"><small>${esc(shortName)}</small></td>
              <td>${esc(r.name || '-')}${r.company ? `<br><small>${esc(r.company)}</small>` : ''}</td>
              <td style="white-space:nowrap;">${esc(r.document || '-')}</td>
              <td style="white-space:nowrap;">${esc(r.cert_valid_until || '-')}${r.expired ? '<br><span class="badge badge-red">Vencido</span>' : ''}</td>
              <td><span class="badge ${badgeClass}">${badgeLabel}</span></td>
              <td><small>${esc(r.reason || '-')}</small></td>
            </tr>
          `;
          }).join('')}
        </tbody>
      </table>
    `;

    document.getElementById('cert-batch-preview-area').classList.remove('hidden');
    document.getElementById('btn-cert-batch-commit').classList.toggle('hidden', (s.create + s.update) === 0);
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-cert-batch-commit').addEventListener('click', async () => {
  const validRows = pendingCertBatchRows.filter((r) => r.action === 'create' || r.action === 'update');
  if (!validRows.length) return;
  try {
    const res = await api('/api/clients/certificates/batch-commit', {
      method: 'POST',
      body: JSON.stringify({ rows: validRows })
    });
    certBatchModal.classList.add('hidden');
    showToast(`Lote concluído: ${res.created} criados, ${res.updated} atualizados.`);
    loadClients();
    loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
});

// Modal Importar CSV
const csvModal = document.getElementById('csv-modal');
let pendingCsvText = '';

document.getElementById('btn-import-csv').addEventListener('click', () => {
  pendingCsvText = '';
  document.getElementById('csv-file-input').value = '';
  document.getElementById('csv-preview-area').classList.add('hidden');
  document.getElementById('btn-csv-commit').classList.add('hidden');
  csvModal.classList.remove('hidden');
});

document.getElementById('btn-close-csv-modal').addEventListener('click', () => csvModal.classList.add('hidden'));

document.getElementById('csv-file-input').addEventListener('change', async (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  try {
    pendingCsvText = await file.text();
    const preview = await api('/api/clients/import/preview', {
      method: 'POST',
      body: JSON.stringify({ csvText: pendingCsvText })
    });

    document.getElementById('csv-summary').innerHTML = `
      <span class="badge badge-green">Válidos: ${preview.summary.valid}</span>
      <span class="badge badge-warn">Duplicados: ${preview.summary.duplicate}</span>
      <span class="badge badge-red">Inválidos: ${preview.summary.invalid}</span>
    `;

    document.getElementById('csv-preview-table').innerHTML = `
      <table>
        <thead><tr><th>Linha</th><th>Nome</th><th>WhatsApp</th><th>Status</th><th>Motivo</th></tr></thead>
        <tbody>
          ${preview.rows.map((r) => `
            <tr>
              <td>${r.line}</td>
              <td>${esc(r.data.name || '-')}</td>
              <td>${esc(r.data.whatsapp || '-')}</td>
              <td><span class="badge ${r.status === 'valid' ? 'badge-green' : r.status === 'duplicate' ? 'badge-warn' : 'badge-red'}">${r.status === 'valid' ? 'Válido' : r.status === 'duplicate' ? 'Duplicado' : 'Inválido'}</span></td>
              <td>${esc(r.reason || '-')}</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    `;

    document.getElementById('csv-preview-area').classList.remove('hidden');
    document.getElementById('btn-csv-commit').classList.toggle('hidden', preview.summary.valid === 0);
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-csv-commit').addEventListener('click', async () => {
  if (!pendingCsvText) return;
  try {
    const res = await api('/api/clients/import/commit', {
      method: 'POST',
      body: JSON.stringify({ csvText: pendingCsvText })
    });
    csvModal.classList.add('hidden');
    showToast(`Importação concluída: ${res.imported} importados, ${res.skippedDuplicates} duplicados ignorados.`);
    loadClients();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('client-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const id = document.getElementById('client-id').value;
    const payload = {
      name: document.getElementById('client-name').value,
      company: document.getElementById('client-company').value,
      whatsapp: document.getElementById('client-whatsapp').value,
      email: document.getElementById('client-email').value,
      document: document.getElementById('client-document').value,
      cert_valid_until: document.getElementById('client-cert-valid').value,
      tags: document.getElementById('client-tags').value,
      active: document.getElementById('client-active').checked,
      allow_empty_whatsapp: clientModalAllowEmptyWhatsapp
    };
    await api(id ? `/api/clients/${id}` : '/api/clients', {
      method: id ? 'PUT' : 'POST',
      body: JSON.stringify(payload)
    });
    clientModal.classList.add('hidden');
    showToast('Cliente salvo com sucesso!');
    loadClients();
  } catch (err) {
    showToast(err.message, true);
  }
});

['filter-client-search', 'filter-client-status', 'filter-client-tag'].forEach((id) => {
  document.getElementById(id).addEventListener('input', loadClients);
});

document.getElementById('clients-list').addEventListener('click', async (e) => {
  const editId = e.target.dataset.editClient;
  const delId = e.target.dataset.delClient;
  if (editId) {
    const client = state.clients.find((c) => c.id === Number(editId));
    openClientModal(client);
  }
  if (delId) {
    try {
      const res = await api(`/api/clients/${delId}`, { method: 'DELETE' });
      showToast(res.action === 'deactivated' ? 'Cliente inativado (possui histórico).' : 'Cliente excluído.');
      loadClients();
    } catch (err) {
      showToast(err.message, true);
    }
  }
});

// Templates
document.getElementById('var-chips').addEventListener('click', (e) => {
  if (!e.target.matches('.chip')) return;
  const ta = document.getElementById('tpl-body');
  ta.value += (ta.value && !ta.value.endsWith(' ') ? ' ' : '') + e.target.dataset.var;
  updateTemplatePreview();
});
document.getElementById('tpl-body').addEventListener('input', updateTemplatePreview);
document.getElementById('tpl-category').addEventListener('change', updateTemplatePreview);

function resetTemplateForm() {
  document.getElementById('template-form-title').textContent = 'Novo Template';
  document.getElementById('tpl-id').value = '';
  document.getElementById('template-form').reset();
  updateTemplatePreview();
}
function startNewTemplate() {
  resetTemplateForm();
  const titleInput = document.getElementById('tpl-title');
  const formCard = document.getElementById('template-form').closest('.card');
  if (formCard) {
    formCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    formCard.classList.remove('card-highlight');
    void formCard.offsetWidth;
    formCard.classList.add('card-highlight');
  }
  titleInput.focus();
}
document.getElementById('btn-new-template').addEventListener('click', startNewTemplate);
document.getElementById('btn-reset-tpl').addEventListener('click', resetTemplateForm);

document.getElementById('template-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const id = document.getElementById('tpl-id').value;
    const payload = {
      title: document.getElementById('tpl-title').value,
      category: document.getElementById('tpl-category').value,
      body: document.getElementById('tpl-body').value
    };
    await api(id ? `/api/templates/${id}` : '/api/templates', {
      method: id ? 'PUT' : 'POST',
      body: JSON.stringify(payload)
    });
    showToast('Template salvo!');
    resetTemplateForm();
    loadTemplates();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('templates-list').addEventListener('click', async (e) => {
  const editId = e.target.dataset.editTpl;
  const delId = e.target.dataset.delTpl;
  if (editId) {
    const tpl = state.templates.find((t) => t.id === Number(editId));
    document.getElementById('template-form-title').textContent = 'Editar Template';
    document.getElementById('tpl-id').value = tpl.id;
    document.getElementById('tpl-title').value = tpl.title;
    document.getElementById('tpl-category').value = tpl.category;
    document.getElementById('tpl-body').value = tpl.body;
    updateTemplatePreview();
  }
  if (delId) {
    try {
      await api(`/api/templates/${delId}`, { method: 'DELETE' });
      showToast('Template excluído.');
      loadTemplates();
    } catch (err) {
      showToast(err.message, true);
    }
  }
});

// Automações
document.getElementById('rule-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/rules', {
      method: 'POST',
      body: JSON.stringify({
        name: document.getElementById('rule-name').value,
        template_id: Number(document.getElementById('rule-template').value),
        day_of_month: Number(document.getElementById('rule-day').value),
        send_time: document.getElementById('rule-time').value || '00:00',
        target_tag: document.getElementById('rule-tag').value
      })
    });
    e.target.reset();
    showToast('Regra automática criada!');
    loadRules();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('rules-list').addEventListener('click', async (e) => {
  const toggleId = e.target.dataset.toggleRule;
  const delId = e.target.dataset.delRule;
  if (toggleId) {
    await api(`/api/rules/${toggleId}/toggle`, { method: 'PATCH', body: '{}' });
    loadRules();
  }
  if (delId) {
    await api(`/api/rules/${delId}`, { method: 'DELETE' });
    showToast('Regra removida.');
    loadRules();
  }
});

// Aviso Avulso
document.getElementById('adhoc-template').addEventListener('change', (e) => {
  const tpl = state.templates.find((t) => t.id === Number(e.target.value));
  if (tpl) {
    document.getElementById('adhoc-category').value = tpl.category;
    document.getElementById('adhoc-body').value = tpl.body;
    updateAdHocPreview(state.clients[0]);
  }
});
['adhoc-body', 'adhoc-competence', 'adhoc-vencimento', 'adhoc-category'].forEach((id) => {
  document.getElementById(id).addEventListener('input', () => updateAdHocPreview(state.clients[0]));
});

let adhocPollTimer = null;

function renderAdHocJobState(job, notifyCompletion = false) {
  const submitBtn = document.getElementById('btn-adhoc-submit');
  const cancelBtn = document.getElementById('btn-adhoc-cancel');
  const box = document.getElementById('adhoc-progress-box');
  const textEl = document.getElementById('adhoc-progress-text');
  const phaseEl = document.getElementById('adhoc-progress-phase');
  const barEl = document.getElementById('adhoc-progress-bar');

  const isRunning = job.status === 'running';
  if (submitBtn) submitBtn.disabled = isRunning;
  if (cancelBtn) {
    cancelBtn.classList.toggle('hidden', !isRunning);
    cancelBtn.disabled = Boolean(job.cancel_requested);
  }

  if (job.status === 'idle') {
    if (box) box.classList.add('hidden');
    return;
  }

  if (box) box.classList.remove('hidden');
  const total = Number(job.total || 0);
  const processed = Number(job.processed || 0);
  const pct = total > 0 ? Math.round((processed / total) * 100) : 0;
  if (barEl) barEl.value = pct;

  const phaseLabels = {
    sending: `Enviando bloco ${job.current_block || 1}/${job.total_blocks || 1}...`,
    waiting_next_message: 'Aguardando intervalo anti-banimento (8–15s)...',
    pausing_between_blocks: 'Pausa estendida entre blocos...',
    done: job.status === 'cancelled' ? 'Lote cancelado' : job.status === 'failed' ? 'Falha no lote' : 'Lote concluído'
  };
  if (textEl) textEl.textContent = `${processed} de ${total} processados (${job.sent || 0} enviados, ${job.failed || 0} falhas)`;
  if (phaseEl) phaseEl.textContent = job.cancel_requested && isRunning ? 'Cancelando após envio atual...' : (phaseLabels[job.phase] || '');

  if (Array.isArray(job.logs) && job.logs.length > 0) {
    document.getElementById('adhoc-result').innerHTML = renderLogsTable(job.logs);
  }

  if (!isRunning) {
    if (adhocPollTimer) {
      clearInterval(adhocPollTimer);
      adhocPollTimer = null;
    }
    if (notifyCompletion) {
      if (job.status === 'cancelled') {
        showToast(`Envio cancelado (${job.sent} enviados, ${job.failed} falhas).`, true);
      } else if (job.status === 'failed') {
        showToast(job.error || 'Falha ao processar o lote.', true);
      } else if (job.sent === 0 && job.failed > 0) {
        showToast(`Nenhum aviso enviado: ${job.failed} falha(s). Veja os detalhes na tabela.`, true);
      } else if (job.failed > 0) {
        showToast(`Lote concluído com ressalvas: ${job.sent} enviados, ${job.failed} falhas.`, true);
      } else {
        showToast(`Aviso enviado para ${job.sent} cliente(s)!`);
      }
    }
  }
}

async function syncAdHocBatchStatus(notifyOnFinish = false) {
  const job = await api('/api/dispatch/adhoc/status');
  renderAdHocJobState(job, notifyOnFinish);
  if (job.status === 'running' && !adhocPollTimer) {
    adhocPollTimer = setInterval(() => {
      syncAdHocBatchStatus(true).catch(() => {});
    }, 1200);
  }
  return job;
}

document.getElementById('btn-adhoc-cancel').addEventListener('click', async () => {
  try {
    const job = await api('/api/dispatch/adhoc/cancel', { method: 'POST' });
    renderAdHocJobState(job, false);
    showToast('Cancelamento solicitado. Aguardando o envio atual...');
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('adhoc-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const allBoxes = document.querySelectorAll('.adhoc-client-cb');
    const selectedIds = [...document.querySelectorAll('.adhoc-client-cb:checked')].map((cb) => Number(cb.value));
    const tagVal = document.getElementById('adhoc-tag').value.trim();

    if (selectedIds.length === 0 && !tagVal) {
      const ok = window.confirm(
        `Nenhum cliente ou tag foi selecionado. Deseja disparar para todos os ${allBoxes.length} cliente(s) ativo(s)?`
      );
      if (!ok) return;
    }

    const job = await api('/api/dispatch/adhoc/start', {
      method: 'POST',
      body: JSON.stringify({
        template_id: document.getElementById('adhoc-template').value || null,
        category: document.getElementById('adhoc-category').value,
        competence: document.getElementById('adhoc-competence').value,
        vencimento: document.getElementById('adhoc-vencimento').value,
        custom_body: document.getElementById('adhoc-body').value,
        tag: tagVal,
        client_ids: selectedIds
      })
    });
    renderAdHocJobState(job, true);
    if (job.status === 'running' && !adhocPollTimer) {
      adhocPollTimer = setInterval(() => {
        syncAdHocBatchStatus(true).catch(() => {});
      }, 1200);
    }
  } catch (err) {
    showToast(err.message, true);
  }
});

// Histórico
[
  'filter-log-client',
  'filter-log-category',
  'filter-log-status',
  'filter-log-competence',
  'filter-log-from',
  'filter-log-to'
].forEach((id) => {
  document.getElementById(id).addEventListener('change', loadHistory);
});

document.getElementById('btn-clear-log-filters').addEventListener('click', () => {
  [
    'filter-log-client',
    'filter-log-category',
    'filter-log-status',
    'filter-log-competence',
    'filter-log-from',
    'filter-log-to'
  ].forEach((id) => {
    document.getElementById(id).value = '';
  });
  loadHistory();
});

document.getElementById('history-list').addEventListener('click', async (e) => {
  const btn = e.target.closest('[data-retry-log]');
  if (!btn) return;
  const logId = btn.dataset.retryLog;
  btn.disabled = true;
  try {
    const res = await api(`/api/logs/${logId}/retry`, { method: 'POST' });
    showToast(res.ok ? 'Mensagem reenviada com sucesso!' : `Falha no reenvio: ${res.error_message || 'erro'}`, res.ok ? 'success' : 'error');
    await loadHistory();
    await loadDashboard();
  } catch (err) {
    showToast(err.message, 'error');
    btn.disabled = false;
  }
});

document.getElementById('btn-retry-failed-logs').addEventListener('click', async () => {
  const btn = document.getElementById('btn-retry-failed-logs');
  btn.disabled = true;
  try {
    const res = await api('/api/logs/retry-failed', {
      method: 'POST',
      body: JSON.stringify({
        client_id: document.getElementById('filter-log-client').value || null,
        category: document.getElementById('filter-log-category').value,
        competence: document.getElementById('filter-log-competence').value,
        from: document.getElementById('filter-log-from').value,
        to: document.getElementById('filter-log-to').value
      })
    });
    showToast(`Reenvio em lote: ${res.sent} enviado(s), ${res.failed} falha(s).`, res.failed > 0 ? 'error' : 'success');
    await loadHistory();
    await loadDashboard();
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
});

// Recebimentos por competência
['receipts-competence', 'receipts-status'].forEach((id) => {
  document.getElementById(id).addEventListener('change', loadReceipts);
});
['receipts-tag', 'receipts-search'].forEach((id) => {
  document.getElementById(id).addEventListener('input', loadReceipts);
});

document.getElementById('receipts-list').addEventListener('click', async (e) => {
  const markBtn = e.target.closest('[data-mark-receipt]');
  const approveBtn = e.target.closest('[data-approve-receipt]');
  const unmarkBtn = e.target.closest('[data-unmark-receipt]');
  const rejectBtn = e.target.closest('[data-reject-receipt]');
  const rejectNotifyBtn = e.target.closest('[data-reject-notify-receipt]');
  const competence = document.getElementById('receipts-competence').value;

  if (markBtn) {
    const clientId = markBtn.dataset.markReceipt;
    const notes = window.prompt('Observação opcional (ex.: Extrato recebido por e-mail):', '') ?? null;
    if (notes === null) return;
    await api(`/api/receipts/${clientId}`, {
      method: 'PUT',
      body: JSON.stringify({ competence, notes })
    });
    showToast('Recebimento confirmado!');
    await loadReceipts();
  } else if (approveBtn) {
    const clientId = approveBtn.dataset.approveReceipt;
    await api(`/api/receipts/${clientId}`, {
      method: 'PUT',
      body: JSON.stringify({ competence, notes: 'Conferido e aprovado' })
    });
    showToast('Documento aprovado como Recebido!');
    await loadReceipts();
  } else if (unmarkBtn) {
    const clientId = unmarkBtn.dataset.unmarkReceipt;
    await api(`/api/receipts/${clientId}?competence=${encodeURIComponent(competence)}`, {
      method: 'DELETE'
    });
    showToast('Recebimento revertido para pendente.');
    await loadReceipts();
  } else if (rejectBtn || rejectNotifyBtn) {
    const notify = Boolean(rejectNotifyBtn);
    const clientId = (rejectBtn || rejectNotifyBtn).dataset[notify ? 'rejectNotifyReceipt' : 'rejectReceipt'];
    const res = await api(`/api/receipts/${clientId}/reject`, {
      method: 'POST',
      body: JSON.stringify({ competence, notify })
    });
    showToast(res.notified ? 'Documento rejeitado e aviso enviado ao cliente!' : 'Documento rejeitado e devolvido para pendente.');
    await loadReceipts();
  }
});

// Autenticação (Setup Inicial / Login / Logout / Troca de senha)
document.getElementById('auth-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById('auth-error');
  errorEl.textContent = '';
  const username = document.getElementById('auth-username').value.trim();
  const password = document.getElementById('auth-password').value;
  const endpoint = state.authMode === 'setup' ? '/api/auth/setup' : '/api/auth/login';

  try {
    const res = await api(endpoint, {
      method: 'POST',
      body: JSON.stringify({ username, password })
    });
    showAppScreen(res.username);
    await loadDashboard();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

document.getElementById('btn-logout').addEventListener('click', async () => {
  try {
    await api('/api/auth/logout', { method: 'POST' });
  } finally {
    showAuthScreen({ initialized: true });
  }
});

document.getElementById('password-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/auth/change-password', {
      method: 'POST',
      body: JSON.stringify({
        currentPassword: document.getElementById('pwd-current').value,
        newPassword: document.getElementById('pwd-next').value
      })
    });
    document.getElementById('password-form').reset();
    showToast('Senha atualizada com sucesso!');
  } catch (err) {
    showToast(err.message, true);
  }
});

async function initAuth() {
  try {
    const status = await api('/api/auth/status');
    if (status.authenticated) {
      showAppScreen(status.username);
      await loadDashboard();
    } else {
      showAuthScreen({ initialized: status.initialized });
    }
  } catch (err) {
    showToast(err.message, true);
  }
}

// Automação de Certificado A1
document.getElementById('cert-auto-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    await api('/api/settings', {
      method: 'PUT',
      body: JSON.stringify({
        cert_auto_enabled: document.getElementById('cfg-cert-auto-enabled').checked,
        cert_auto_milestones: document.getElementById('cfg-cert-auto-milestones').value
      })
    });
    showToast('Automação de Certificado A1 salva!');
    loadRules();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById('btn-run-cert-alerts').addEventListener('click', async () => {
  const out = document.getElementById('cert-auto-result');
  out.textContent = 'Processando alertas de Certificado A1...';
  try {
    const res = await api('/api/dispatch/run-cert-alerts', {
      method: 'POST',
      body: JSON.stringify({ force: true })
    });
    const msg = `Enviados: ${res.sent}, ignorados (já notificados): ${res.skipped}, falhas: ${res.failed}.`;
    out.textContent = msg;
    showToast(msg, res.failed > 0);
  } catch (err) {
    out.textContent = err.message;
    showToast(err.message, true);
  }
});

function showLicenseScreen(status) {
  document.getElementById('auth-view').classList.add('hidden');
  document.getElementById('app-layout').classList.add('hidden');
  document.getElementById('license-view').classList.remove('hidden');
  document.getElementById('license-hwid').value = status.hwid || '';
  document.getElementById('license-reason').textContent =
    status.reason || 'Informe a chave de licença gerada para o código desta máquina.';
  document.getElementById('license-error').textContent = '';
}

document.getElementById('btn-copy-hwid')?.addEventListener('click', async () => {
  const hwid = document.getElementById('license-hwid').value;
  if (!hwid) return;
  try {
    await navigator.clipboard.writeText(hwid);
    showToast('HWID copiado!');
  } catch {
    document.getElementById('license-hwid').select();
  }
});

document.getElementById('license-form')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById('license-error');
  errorEl.textContent = '';
  const licenseKey = document.getElementById('license-key-input').value.trim();
  try {
    await api('/api/license/activate', {
      method: 'POST',
      body: JSON.stringify({ license_key: licenseKey })
    });
    document.getElementById('license-view').classList.add('hidden');
    showToast('Licença ativada com sucesso!');
    await initAuth();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

async function bootstrapApp() {
  try {
    const lic = await api('/api/license/status');
    if (lic.enforced && !lic.active) {
      showLicenseScreen(lic);
      return;
    }
  } catch {
    // Segue para autenticação caso endpoint de licença não esteja restrito
  }
  await initAuth();
}

// Inicialização
bootstrapApp();
