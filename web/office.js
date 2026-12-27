/* Protected fictional workspace. Server-side account records determine permissions. */
let officeAccess = null;

async function openWorkspace() {
    const response = await fetch('/api/access', {cache:'no-store'});
    const access = await response.json();
    if (!access.office) {
        nav();
        return api('dashboard').then(() => render()).catch(showSession);
    }

    officeAccess = access;
    document.body.classList.add('office');
    $('#branch').disabled = $('#role').disabled = true;
    $('#nav').innerHTML = '';
    $('.brand strong').textContent = access.office;
    if (!access.user) {
        $('#clock').textContent = '';
        $('#branchName').textContent = 'Fictional office workspace';
        $('#content').innerHTML = `<form id="officeLogin" class="panel">
            <h1>Sign in to ${esc(access.office)}</h1>
            <label>Username<input name="username" autocomplete="username" required maxlength="40"></label>
            <label>Passphrase<input name="password" type="password" autocomplete="current-password" required maxlength="128"></label>
            <p role="alert" id="loginError"></p>
            <button type="submit" class="primary">Sign in</button>
        </form>`;
        $('#officeLogin').onsubmit = async event => {
            event.preventDefault();
            const login = event.currentTarget;
            login.querySelector('button').disabled = true;
            try {
                await api('login', Object.fromEntries(new FormData(login)));
                location.reload();
            } catch (error) {
                $('#loginError').textContent = error.message;
                login.elements.password.value = '';
                login.querySelector('button').disabled = false;
            }
        };
        return;
    }

    $('#branch').value = access.user.branch;
    $('#role').value = access.user.role;
    $('.controls').insertAdjacentHTML('beforeend',
        '<span>'+esc(access.user.username)+' · '+esc(access.user.role)+'</span><button id="signOut" class="secondary">Sign out</button>');
    $('#signOut').onclick = async () => {
        try {
            await api('logout', {});
            location.reload();
        } catch (error) {
            toast(error.message);
        }
    };
    await go('assurance');
}

function officeNav() {
    $('#nav').innerHTML = '<button data-page="assurance" class="active">Revenue assurance</button>' +
        '<button id="openReviews">Scheduled reviews</button><button id="openQueue">All cases</button>';
    $('#openReviews').onclick = () => {
        const panel = $('#reviewPanel');
        if (panel) {
            panel.open = true;
            panel.scrollIntoView();
        }
    };
    $('#openQueue').onclick = () => $('.ra-queue')?.scrollIntoView();
}

async function showSchedule() {
    const panel = $('#reviewPanel');
    const schedule = await api('reviews');
    if (!panel.isConnected) return;
    let alert = $('#reviewAlert');
    if (!alert) {
        alert = document.createElement('p');
        alert.id = 'reviewAlert';
        alert.className = 'callout warn';
        alert.setAttribute('role','alert');
        panel.before(alert);
    }
    alert.hidden = !schedule.alert;
    alert.textContent = schedule.alert || '';
    const time = value => new Date(value * 1000).toLocaleString();
    const manager = officeAccess.user.role !== 'advisor';
    const status = schedule.enabled ? (schedule.failures ? 'Retry pending' : 'Active') : 'Paused';
    const items = schedule.items;
    panel.innerHTML = `<summary>Scheduled reviews · ${status} · ${items.length} items in last scan</summary>
        <p>Internal reminders use the local computer clock. Case due dates use the fictional branch clock.
        Staff verify all recommendations before acting.</p>
        ${manager ? `<form class="toolbar" id="scheduleForm">
            <label>Review interval<select id="interval">${[15,30,60,240,1440].map(minutes =>
                '<option value="'+minutes+'" '+(minutes === schedule.minutes ? 'selected' : '')+'>'+ (minutes < 60 ? minutes+' minutes' : minutes/60+' hours')+'</option>').join('')}</select></label>
            <button class="primary">Enable or update reviews</button>
            <button type="button" id="pauseSchedule" class="secondary" ${schedule.enabled ? '' : 'disabled'}>Pause</button>
        </form>` : ''}
        <p role="status">${schedule.enabled ? 'Next check '+esc(time(schedule.next_at)) : 'Schedule paused'} · Updated by ${esc(schedule.updated_by)}</p>
        <button id="refreshSchedule" class="secondary">Refresh results</button>
        <div class="reviewInbox">${items.map(item => `<article>
            <div><strong>${esc(item.record_id)} · ${esc(item.topic)}</strong>
            <p>${esc(item.next_step)}</p>
            <small>${esc(item.owner)} · Due ${esc(item.due)} · Source ${esc(item.evidence)}</small></div>
            <button class="secondary" data-ra-case="${esc(item.case_id)}">Open case</button>
        </article>`).join('')}</div>
        <h3>Recent runs</h3>${schedule.runs.map(run =>
            '<p>'+esc(time(run.started))+' · '+esc(run.outcome)+' · '+esc(run.error || run.items+' cases')+'</p>').join('') || '<p>No completed runs yet.</p>'}`;
    const refresh = () => showSchedule().catch(error => toast(error.message));
    $('#refreshSchedule').onclick = refresh;
    if (!manager) return;
    async function save(enabled) {
        try {
            await api('reviews', {enabled, minutes:Number($('#interval').value), confirmed:true});
            await showSchedule();
            toast(enabled ? 'Review scheduled within ten seconds' : 'Review schedule paused');
        } catch (error) {
            toast(error.message);
        }
    }
    $('#scheduleForm').onsubmit = event => { event.preventDefault(); save(true); };
    $('#pauseSchedule').onclick = () => save(false);
}


function accessPanel() {
    const panel = document.createElement('details');
    panel.className = 'panel ra-method';
    panel.innerHTML = '<summary>Branch access and sign-in history</summary><div></div>';
    $('#content').append(panel);
    const body = panel.querySelector('div');
    async function load() {
        try {
            const data = await api('controls');
            body.innerHTML = `<div class="tablewrap"><table>
                <thead><tr><th>User</th><th>Role</th><th>Status</th><th>Unexpired sessions</th><th>Action</th></tr></thead>
                <tbody>${data.accounts.map(account => {
                    const status = !account.enabled ? 'Disabled' :
                        (account.locked_until*1000 > Date.now() ? 'Locked' : 'Active');
                    return `<tr><td>${esc(account.username)}</td><td>${esc(account.role)}</td>
                        <td>${status}</td><td>${account.sessions}</td>
                        <td><button class="secondary" data-signout="${esc(account.username)}"
                            ${account.sessions ? '' : 'disabled'}>Sign out all sessions</button></td></tr>`;
                }).join('')}</tbody></table></div>
                <h3>Recent access events</h3>
                ${data.events.map(event => `<p>${esc(new Date(event.at*1000).toLocaleString())}
                    · ${esc(event.actor)} · ${esc(event.action)}</p>`).join('')}`;
        } catch (error) {
            body.textContent = error.message;
        }
    }
    panel.ontoggle = () => { if (panel.open) load(); };
    body.onclick = async event => {
        const username = event.target.closest('[data-signout]')?.dataset.signout;
        if (!username || !window.confirm('Sign out every session for '+username+'?')) return;
        try {
            await api('controls/revoke', {username, confirmed:true});
            if (username === officeAccess.user.username) location.reload();
            else await load();
        } catch (error) {
            toast(error.message);
        }
    };
}
