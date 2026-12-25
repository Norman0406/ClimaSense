#include "portal/page.h"

#include <algorithm>
#include <string>
#include <utility>

namespace portal {

namespace {

// One style sheet for both pages: mobile first (the page is mostly opened on a phone right after
// joining the setup network), light and dark from the system setting. Everything is inline: there
// is no internet while the portal is open.
constexpr std::string_view kHead =
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
    "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
    "<meta name=\"color-scheme\" content=\"light dark\">"
    "<title>ClimaSense setup</title><style>"
    ":root{--bg:#f2f4f5;--card:#fff;--fg:#1d2327;--mut:#5f6b73;--line:#d5dbdf;--acc:#0a7a6c;--on:#fff;"
    "--err:#b3261e;--errbg:#fbe9e7;--ok:#1b7a3a;--okbg:#e4f3e8}"
    "@media(prefers-color-scheme:dark){:root{--bg:#101416;--card:#1a1f22;--fg:#e3e8eb;--mut:#97a3aa;"
    "--line:#2f383d;--acc:#3cc2b0;--on:#052420;--err:#ff8a80;--errbg:#3a1d1b;--ok:#6fd58f;--okbg:#14291b}}"
    "*{box-sizing:border-box}"
    "body{margin:0;font:16px/1.45 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--fg)}"
    "main{max-width:34rem;margin:0 auto;padding:1.2rem .8rem 1rem}"
    "header{margin:0 .2rem 1rem}h1{font-size:1.5rem;margin:0;overflow-wrap:anywhere}"
    ".id,.hint{color:var(--mut);font-size:.85rem;font-weight:400}"
    ".chips{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.6rem}"
    ".chip{font-size:.8rem;padding:.2rem .65rem;border-radius:1rem;background:var(--card);border:1px solid var(--line)}"
    ".chip:before{content:'';display:inline-block;width:.5rem;height:.5rem;border-radius:50%;margin-right:.4rem;"
    "background:var(--mut)}.chip.on:before{background:var(--ok)}"
    "section{background:var(--card);border:1px solid var(--line);border-radius:.8rem;padding:1rem;margin:0 0 1rem}"
    "h2{font-size:1.05rem;margin:0 0 .2rem}"
    "label{display:block;margin:.9rem 0 .3rem;font-weight:600;font-size:.95rem}"
    "input[type=text],input[type=password],select{width:100%;min-width:0;padding:.65rem .7rem;font:inherit;"
    "color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:.5rem}"
    "input:focus,select:focus{outline:2px solid var(--acc);outline-offset:1px}"
    "[aria-invalid=true]{border-color:var(--err)!important}"
    "label.chk{display:flex;gap:.6rem;font-weight:400;margin:.8rem 0 0}"
    ".chk input{width:1.2rem;height:1.2rem;margin:.15rem 0 0;accent-color:var(--acc);flex:none}"
    ".err{color:var(--err);font-size:.88rem;margin-top:.3rem}"
    ".note{border-radius:.6rem;padding:.75rem .9rem;margin:0 0 1rem;background:var(--errbg);color:var(--err)}"
    ".note.ok{background:var(--okbg);color:var(--ok)}"
    ".row{display:flex;gap:.5rem}"
    "button,.btn{font:inherit;font-weight:600;border:0;border-radius:.5rem;padding:.65rem 1rem;background:var(--acc);"
    "color:var(--on);cursor:pointer;text-decoration:none;white-space:nowrap}"
    ".btn{background:none;color:var(--acc);border:1px solid var(--line)}button:disabled{opacity:.6}"
    ".save{position:sticky;bottom:0;padding:.8rem 0 1rem;margin-bottom:.4rem;"
    "background:linear-gradient(transparent,var(--bg) 40%)}.save button{width:100%;padding:.85rem}"
    "details{margin-top:1rem;border-top:1px solid var(--line);padding-top:.7rem}"
    "summary{cursor:pointer;color:var(--acc);font-weight:600}"
    "input[type=file]{width:100%;margin:.8rem 0 0;font-size:.9rem}progress{width:100%;margin-top:.6rem}"
    "footer{color:var(--mut);font-size:.8rem;text-align:center;margin:1rem 0}"
    "[hidden]{display:none!important}"
    "</style></head><body><main>";

constexpr std::string_view kTail = "</main></body></html>";

// The page's one script: the network selector (show the name field for "other", tick "open
// network" for an open one, refill the list after a rescan without losing what was typed), the
// MQTT login (the "no user name or password" toggle disables both fields, and is ticked when
// both are left empty; unticking it brings back the user name that was there), the
// "Saving..." state, and the firmware upload (the file as the request body: no multipart parsing
// on the device), with its progress.
constexpr std::string_view kScript =
    "var $=function(i){return document.getElementById(i)},sel=$('network'),pw=$('password'),op=$('open');"
    "function pick(e){var o=sel.options[sel.selectedIndex];$('other').hidden=sel.value!='other';"
    "if($('keep'))$('keep').hidden=!(o&&o.hasAttribute('data-saved'));"
    "if(o&&e)op.checked=o.getAttribute('data-open')=='1';openchk()}"
    "function openchk(){pw.disabled=op.checked;if(op.checked)pw.value=''}"
    "sel.onchange=pick;op.onchange=openchk;pick();"
    "var mu=$('mqtt_user'),mp=$('mqtt_pass'),mn=$('mqtt_nopass'),mu0=mu.value;"
    "function mqchk(){mu.disabled=mp.disabled=mn.checked;"
    "if(mn.checked){if(mu.value)mu0=mu.value;mu.value=mp.value=''}else if(!mu.value)mu.value=mu0}"
    "mu.onchange=mp.onchange=function(){if(!mu.value&&!mp.value){mn.checked=true;mqchk()}};"
    "mn.onchange=mqchk;mqchk();"
    "$('rescan').onclick=function(e){e.preventDefault();var b=this,v=sel.value;b.textContent='Scanning…';"
    "fetch('/networks').then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){sel.innerHTML=h;"
    "sel.value=v;if(sel.value!=v){if(v.indexOf('n:')==0){$('ssid').value=v.slice(2)}sel.value='other'}"
    "b.textContent='Scan';pick()}).catch(function(){b.textContent='Retry'})};"
    "$('f').onsubmit=function(){var b=$('save');b.disabled=true;b.textContent='Saving…'};";

constexpr std::string_view kUpdateScript =
    "$('fw').onsubmit=function(e){e.preventDefault();var f=$('fwfile').files[0];if(!f)return;"
    "var m=$('fwmsg'),p=$('fwbar'),x=new XMLHttpRequest();m.hidden=p.hidden=false;p.value=0;m.className='note ok';"
    "m.textContent='Uploading, please wait…';"
    "x.upload.onprogress=function(ev){if(ev.lengthComputable){p.value=ev.loaded/ev.total;"
    "if(ev.loaded>=ev.total)m.textContent='Checking the image…'}};"
    "x.onload=function(){p.hidden=true;m.className=x.status==200?'note ok':'note';m.textContent=x.responseText};"
    "x.onerror=function(){p.hidden=true;m.className='note ok';"
    "m.textContent='The connection was lost. If the device restarted, the update went through.'};"
    "x.open('POST','/update'+($('fwforce').checked?'?force=1':''));x.send(f)};"
    // From a URL: the device downloads it itself; the page asks for its progress once a second.
    "function fwsay(ok,t){var m=$('fwmsg');m.hidden=false;m.className=ok?'note ok':'note';m.textContent=t}"
    "function fwpoll(){fetch('/update_status').then(function(r){return r.json()}).then(function(s){"
    "var p=$('fwbar'),d=s.detail?': '+s.detail:'';"
    "if(s.state=='downloading'){p.hidden=false;p.value=(s.progress||0)/100;fwsay(1,'Downloading… '+(s.progress||0)+' %')}"
    "else if(s.state=='restarting'){p.hidden=true;fwsay(1,'Installed. The device restarts and tries the new "
    "version; if it does not come up properly, it returns to the previous one by itself.');return}"
    "else if(s.state=='current'){p.hidden=true;fwsay(1,'Already running'+d+'; nothing to install.');$('fwgo').disabled=false;return}"
    "else if(s.state=='failed'||s.state=='refused'){p.hidden=true;fwsay(0,'Not installed'+d);$('fwgo').disabled=false;return}"
    "else fwsay(1,'Connecting…');setTimeout(fwpoll,1000)}).catch(function(){setTimeout(fwpoll,2000)})}"
    "$('fwu').onsubmit=function(e){e.preventDefault();var u=$('fwurl').value.trim();if(!u)return;"
    "var b=$('fwgo');b.disabled=true;fwsay(1,'Starting…');"
    "fetch('/update_url',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},"
    "body:'url='+encodeURIComponent(u)+($('fwforce').checked?'&force=1':'')}).then(function(r){"
    "return r.text().then(function(t){if(r.ok)fwpoll();else{fwsay(0,t);b.disabled=false}})})"
    ".catch(function(){fwsay(0,'The device did not answer.');b.disabled=false})};";

const FieldError *error_for(std::span<const FieldError> errors, std::string_view field)
{
    const auto it = std::find_if(errors.begin(), errors.end(), [&](const FieldError &e) { return e.field == field; });
    return it == errors.end() ? nullptr : &*it;
}

void field_error(std::string &out, std::span<const FieldError> errors, std::string_view field)
{
    if (const FieldError *e = error_for(errors, field)) {
        out += "<div class=\"err\">";
        out += html_escape(e->message);
        out += "</div>";
    }
}

// An input whose name and id are `name`; marked invalid if the form had an error for it.
void input(std::string &out, std::span<const FieldError> errors, std::string_view type, std::string_view name,
           std::string_view value, std::string_view extra = {})
{
    out += "<input type=\"";
    out += type;
    out += "\" name=\"";
    out += name;
    out += "\" id=\"";
    out += name;
    out += "\"";
    if (type != "password") {
        out += " value=\"";
        out += html_escape(value);
        out += "\"";
    }
    if (error_for(errors, name) != nullptr) {
        out += " aria-invalid=\"true\"";
    }
    out += extra;
    out += ">";
}

void label(std::string &out, std::string_view for_id, std::string_view text, std::string_view hint = {})
{
    out += "<label for=\"";
    out += for_id;
    out += "\">";
    out += text;
    if (!hint.empty()) {
        out += " <span class=\"hint\">";
        out += hint;
        out += "</span>";
    }
    out += "</label>";
}

void checkbox(std::string &out, std::string_view name, bool checked, std::string_view text)
{
    out += "<label class=\"chk\"><input type=\"checkbox\" id=\"";
    out += name;
    out += "\" name=\"";
    out += name;
    out += "\" value=\"1\"";
    out += checked ? " checked>" : ">";
    out += "<span>";
    out += text;
    out += "</span></label>";
}

// A <select> whose name and id are `name`, with one <option> per (value, text); `current` is selected.
void select(std::string &out, std::span<const FieldError> errors, std::string_view name, std::string_view current,
            std::span<const std::pair<std::string_view, std::string_view>> options)
{
    out += "<select name=\"";
    out += name;
    out += "\" id=\"";
    out += name;
    out += "\"";
    if (error_for(errors, name) != nullptr) {
        out += " aria-invalid=\"true\"";
    }
    out += ">";
    for (const auto &[value, text] : options) {
        out += "<option value=\"";
        out += value;
        out += value == current ? "\" selected>" : "\">";
        out += text;
        out += "</option>";
    }
    out += "</select>";
}

void chip(std::string &out, bool on, std::string_view text)
{
    out += on ? "<span class=\"chip on\">" : "<span class=\"chip\">";
    out += text;
    out += "</span>";
}

void section(std::string &out, std::string_view title, std::string_view hint = {})
{
    out += "<section><h2>";
    out += title;
    out += "</h2>";
    if (!hint.empty()) {
        out += "<div class=\"hint\">";
        out += hint;
        out += "</div>";
    }
}

void details(std::string &out, bool open, std::string_view summary)
{
    out += open ? "<details open><summary>" : "<details><summary>";
    out += summary;
    out += "</summary>";
}

}  // namespace

std::string html_escape(std::string_view text)
{
    std::string out;
    out.reserve(text.size());
    for (const char c : text) {
        switch (c) {
        case '&':  out += "&amp;"; break;
        case '<':  out += "&lt;"; break;
        case '>':  out += "&gt;"; break;
        case '"':  out += "&quot;"; break;
        case '\'': out += "&#39;"; break;
        default:   out.push_back(c); break;
        }
    }
    return out;
}

bool network_listed(std::span<const net::AccessPoint> networks, std::string_view ssid)
{
    return std::any_of(networks.begin(), networks.end(), [&](const net::AccessPoint &ap) { return ap.ssid == ssid; });
}

std::string render_network_options(std::span<const net::AccessPoint> networks, std::string_view current_ssid,
                                   bool force_other)
{
    std::string out;
    out.reserve(80 + networks.size() * 80);
    const bool other = force_other || (!current_ssid.empty() && !network_listed(networks, current_ssid));
    if (current_ssid.empty() && !other) {
        out += "<option value=\"\" selected>Choose a network\xE2\x80\xA6</option>";
    }
    if (networks.empty()) {
        out += "<option value=\"\" disabled>No networks found nearby</option>";
    }
    for (const auto &ap : networks) {
        const bool current = !other && ap.ssid == current_ssid;
        out += "<option value=\"";
        out += field::kNetworkPrefix;
        out += html_escape(ap.ssid);
        out += ap.secure ? "\" data-open=\"0\"" : "\" data-open=\"1\"";
        out += current ? " data-saved selected>" : ">";
        out += html_escape(ap.ssid);
        out += "</option>";
    }
    out += force_other ? "<option value=\"other\" selected>"
           : other     ? "<option value=\"other\" data-saved selected>"
                       : "<option value=\"other\">";
    out += "Other / hidden network\xE2\x80\xA6</option>";
    return out;
}

std::string render_settings_page(const PageModel &m)
{
    std::string out;
    out.reserve(12288);
    out += kHead;

    const std::string_view name = m.device != nullptr ? m.device->name.view() : std::string_view{};
    const std::string_view ssid = m.net != nullptr ? m.net->ssid.view() : std::string_view{};
    const telemetry::MqttSettings empty_mqtt;
    const telemetry::MqttSettings &mq = m.mqtt != nullptr ? *m.mqtt : empty_mqtt;

    // Header: name, ID and the state of the connections.
    out += "<header><h1>";
    out += html_escape(name.empty() ? std::string_view("ClimaSense") : name);
    out += "</h1><div class=\"id\">";
    out += html_escape(m.device_id);
    out += "</div><div class=\"chips\">";
    if (ssid.empty()) {
        chip(out, false, "Wi-Fi not set up");
    } else {
        chip(out, m.wifi_connected, std::string(m.wifi_connected ? "Connected to " : "Not connected to ") + html_escape(ssid));
    }
    if (mq.host.empty()) {
        chip(out, false, "MQTT off");
    } else {
        chip(out, m.mqtt_connected, m.mqtt_connected ? "Broker connected" : "Broker not connected");
    }
    out += "</div></header>";

    if (!m.notice.empty()) {
        out += "<div class=\"note\">";
        out += html_escape(m.notice);
        out += "</div>";
    }
    if (!m.errors.empty()) {
        out += "<div class=\"note\"><b>Not saved:</b> please correct the fields marked below.</div>";
    }

    out += "<form id=\"f\" method=\"post\" action=\"/save\">";

    // --- Wi-Fi network ---
    section(out, "Wi-Fi network");
    const bool other = m.other_network || (!ssid.empty() && !network_listed(m.networks, ssid));
    const std::string_view other_name = m.other_network ? m.other_ssid : other ? ssid : std::string_view{};
    label(out, "network", "Network");
    out += "<div class=\"row\"><select name=\"network\" id=\"network\"";
    if (error_for(m.errors, field::kSsid) != nullptr && !other) {
        out += " aria-invalid=\"true\"";
    }
    out += ">";
    out += render_network_options(m.networks, ssid, m.other_network);
    out += "</select><a class=\"btn\" id=\"rescan\" href=\"/scan\">Scan</a></div>";
    // The name field for "other": the script hides it unless "other" is chosen; without the
    // script it stays visible, so a hidden network can still be entered.
    out += "<div id=\"other\">";
    label(out, "ssid", "Network name", "(as written, upper and lower case matter)");
    input(out, m.errors, "text", field::kSsid, other_name, " maxlength=\"32\" autocomplete=\"off\" autocapitalize=\"off\"");
    if (other && !m.other_network) {
        out += "<div class=\"hint\">Not found nearby: it may be hidden or out of range.</div>";
    }
    out += "</div>";
    field_error(out, m.errors, field::kSsid);

    // Password: never written into the page.
    out += "<label for=\"password\">Password";
    if (m.password_stored) {
        out += " <span class=\"hint\" id=\"keep\">(leave empty to keep the stored one)</span>";
    }
    out += "</label>";
    input(out, m.errors, "password", field::kPassword, {}, " autocomplete=\"off\" maxlength=\"64\"");
    field_error(out, m.errors, field::kPassword);
    // Ticked when the network set up has no password, so the toggle shows what is stored. Not on a
    // page with errors: its network may be a new one, whose password the user still has to enter.
    checkbox(out, field::kOpenNetwork, m.errors.empty() && !ssid.empty() && !m.password_stored,
             "Open network (no password)");

    const bool advanced_error = error_for(m.errors, field::kCountry) != nullptr ||
                                error_for(m.errors, field::kSntpServer) != nullptr ||
                                error_for(m.errors, field::kTimezone) != nullptr ||
                                error_for(m.errors, field::kPowerSave) != nullptr;
    details(out, advanced_error, "Country, time server, time zone, power save");
    label(out, "country", "Wi-Fi country", "(two letters, e.g. CH)");
    input(out, m.errors, "text", field::kCountry, m.net != nullptr ? m.net->country.view() : std::string_view{},
          " maxlength=\"2\" autocapitalize=\"characters\"");
    field_error(out, m.errors, field::kCountry);
    label(out, "sntp", "Time server");
    input(out, m.errors, "text", field::kSntpServer, m.net != nullptr ? m.net->sntp_server.view() : std::string_view{},
          " maxlength=\"63\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kSntpServer);
    label(out, "tz", "Time zone", "(POSIX TZ string)");
    input(out, m.errors, "text", field::kTimezone, m.net != nullptr ? m.net->timezone.view() : std::string_view{},
          " maxlength=\"63\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kTimezone);
    label(out, "wifi_ps", "Power save", "(less radio time, less heat)");
    static constexpr std::pair<std::string_view, std::string_view> kPowerSaveOptions[] = {
        {"min", "Normal (modem sleep)"},
        {"max", "More (slower to receive)"},
        {"off", "Off (radio always on; not with the Bluetooth scan)"},
    };
    select(out, m.errors, field::kPowerSave,
           net::power_save_name(m.net != nullptr ? m.net->power_save : net::PowerSave::Min), kPowerSaveOptions);
    field_error(out, m.errors, field::kPowerSave);
    out += "</details></section>";

    // --- Device ---
    section(out, "Device");
    out += "<input type=\"hidden\" name=\"device_form\" value=\"1\">";
    label(out, "name", "Name", "(e.g. Living room; empty: the ID)");
    input(out, m.errors, "text", field::kName, name, " maxlength=\"32\"");
    field_error(out, m.errors, field::kName);
    checkbox(out, field::kStatusLed, m.device == nullptr || m.device->status_led,
             "Status LED <span class=\"hint\">(off: dark, except in setup and when the button asks)</span>");
    checkbox(out, field::kMqttConfig, m.device == nullptr || m.device->mqtt_config,
             "Configuration over MQTT <span class=\"hint\">(anyone who can reach the broker can change these "
             "settings, except Wi-Fi, broker and the dedicated charger)</span>");
    if (m.radar) {
        out += "<input type=\"hidden\" name=\"charger_form\" value=\"1\">";
        checkbox(out, field::kRadarInstalled, m.device != nullptr && m.device->radar_installed,
                 "Radar installed <span class=\"hint\">(LD2412 or LD2410S on J6; the unit finds out which). "
                 "Tick and save before fitting it. Needs 3 A USB-C or a dedicated 5 V / 2 A USB-A charger: "
                 "on 1.5 A only this setup page works. Off: no 5 V on the connector.</span>");
        checkbox(out, field::kDedicatedUsbA, m.device != nullptr && m.device->dedicated_usb_a,
                 "Dedicated USB-A charger <span class=\"hint\">(Rev 2.0, verified 5 V / 2 A or higher only). "
                 "Most are recognised without this; tick it for one that is not. "
                 "Restarts automatically after power loss. Disable before moving to a computer or another "
                 "supply. A sleeping host or charge-only cable may go undetected.</span>");
    }
    if (m.input_current) {
        label(out, "input_limit", "Switch the unit off above",
              "(mA, 500 to 1100: the whole unit's current over ten seconds. It then stays off until it is unplugged)");
        input(out, m.errors, "text", field::kInputLimit,
              std::to_string(m.device != nullptr ? m.device->input_limit_ma : board::kDefaultInputLimitMa),
              " maxlength=\"4\" inputmode=\"numeric\"");
        field_error(out, m.errors, field::kInputLimit);
    }
    out += "</section>";

    // --- A weak USB-A charger: only while something is left out (board/load_plan.h) ---
    if (!m.loads_left_out.empty()) {
        section(out, "Charger too weak",
                "The voltage of the USB-A charger sagged under the unit's load, or the power was lost several times. "
                "Left out because of it: " +
                    html_escape(m.loads_left_out) +
                    ". The rest keeps running. A display that is left out keeps its last picture. Use a stronger "
                    "charger or a shorter cable.");
        if (m.loads_left_out != "none") {
            checkbox(out, field::kRetryLoads, false,
                     "Try everything again <span class=\"hint\">(if the charger was not the cause, for example after "
                     "unplugging the unit several times)</span>");
        }
        out += "</section>";
    }

    // --- Sensor supply: only while it is held off (board/sensor_latch.h) ---
    if (!m.sensor_latch.empty()) {
        section(out, "Sensor supply",
                "Switched off because " + html_escape(m.sensor_latch) +
                    ". All sensors stay off, also after a restart or without power. A short circuit on the board can "
                    "be the cause: unplug the unit and check it for heat marks and smell before switching on again.");
        checkbox(out, field::kReleaseSensors, false,
                 "Checked, switch the sensor supply on again <span class=\"hint\">(stay with the unit for the first "
                 "hour)</span>");
        out += "</section>";
    }

    // --- Display: only on a board that has one. A panel that was given up can still be forgotten ---
    if (!m.display && m.panel_remembered) {
        section(out, "Display",
                m.display_failed
                    ? "The display does not work. If you did not remove the panel, unplug the unit and find the cause."
                    : "The display is switched off at the moment.");
    }
    if (m.display) {
        section(out, "Display",
                "Changes when a shown value changes, at most once in the time below. "
                "The panel's maker asks for at least 180 seconds; shorter wears it sooner.");
        label(out, "disp_refresh", "Refresh at most every", "(seconds, 10 to 3600)");
        input(out, m.errors, "text", field::kDisplayRefresh,
              std::to_string(m.device != nullptr ? m.device->display_refresh_s : settings::kDefaultDisplayRefreshS),
              " maxlength=\"4\" inputmode=\"numeric\"");
        field_error(out, m.errors, field::kDisplayRefresh);
    }
    if (m.panel_remembered) {
        checkbox(out, field::kForgetPanel, false,
                 "Forget the display panel <span class=\"hint\">(only if you have removed it for good. The unit "
                 "remembers that a panel worked here and reports a display fault if it does not answer. "
                 "It remembers again once a panel works)</span>");
    }
    if (m.display || m.panel_remembered) {
        out += "</section>";
    }

    // --- Sensors: one section each ---
    const sensors::SensorSettings default_sensors;
    const sensors::SensorSettings &se = m.sensors != nullptr ? *m.sensors : default_sensors;
    out += "<input type=\"hidden\" name=\"sensor_form\" value=\"1\">";
    section(out, "Temperature and humidity (SHT45)",
            "Read every second and averaged over each message's interval (\"Send every\" below). "
            "Its built-in heater is never used.");
    checkbox(out, field::kSht45, se.sht45, "On <span class=\"hint\">(off: no temperature and humidity; the "
                                           "VOC and NOx sensor then assumes 25 \u00b0C and 50 %)</span>");
    out += "</section>";

    section(out, "CO2 (SCD41)",
            "The largest heat source next to the temperature sensor: the more often, the warmer. "
            "The readings of one publish interval are averaged.");
    label(out, "scd41", "Measurement");
    static constexpr std::pair<std::string_view, std::string_view> kScd41Options[] = {
        {"low_power", "Continuous, every 30 seconds"},
        {"periodic", "Continuous, every 5 seconds (most heat)"},
        {"single_shot", "Single shot at the interval below (readings scatter more)"},
        {"off", "Off"},
    };
    select(out, m.errors, field::kScd41Mode, sensors::scd41_mode_name(se.scd41), kScd41Options);
    field_error(out, m.errors, field::kScd41Mode);
    label(out, "scd41_interval", "Measure every", "(seconds, 10 to 3600. Automatic calibration is off below 300 seconds in single-shot mode)");
    input(out, m.errors, "text", field::kScd41Interval, std::to_string(se.scd41_interval_s),
          " maxlength=\"4\" inputmode=\"numeric\"");
    field_error(out, m.errors, field::kScd41Interval);
    out += "</section>";

    section(out, "VOC and NOx (SGP41)",
            "Read every second; after being off, its VOC index takes a few hours to learn the room again.");
    checkbox(out, field::kSgp41, se.sgp41, "On <span class=\"hint\">(off: its heater off, about 10 mW less)</span>");
    out += "</section>";

    section(out, "Pressure (" + html_escape(m.pressure_sensor) + ")", "Read every second and averaged like the temperature.");
    checkbox(out, field::kBmp58x, se.bmp58x, "On");
    out += "</section>";

    // --- Light and sound: only on a board with them (revision 2.0) ---
    if (m.light_sensor) {
        section(out, "Light (VEML6031X00)",
                "Illuminance and infrared, averaged over each message's interval. Automatic range: the sensor "
                "picks gain and integration time itself, from 0.003 lx up to about 21 000 lx.");
        out += "<input type=\"hidden\" name=\"light_form\" value=\"1\">";
        checkbox(out, field::kLight, se.veml6031, "On <span class=\"hint\">(off: shut down, no light values)</span>");
        label(out, "veml_interval", "Measure every", "(seconds, 1 to 3600)");
        input(out, m.errors, "text", field::kLightInterval, std::to_string(se.veml6031_interval_s),
              " maxlength=\"4\" inputmode=\"numeric\"");
        field_error(out, m.errors, field::kLightInterval);
        label(out, "veml_gain", "Gain");
        static constexpr std::pair<std::string_view, std::string_view> kGainOptions[] = {
            {"auto", "Automatic"}, {"x0.5", "x0.5"}, {"x0.66", "x0.66"}, {"x1", "x1"}, {"x2", "x2"},
        };
        select(out, m.errors, field::kLightGain, sensors::light_gain_name(se.veml6031_gain), kGainOptions);
        field_error(out, m.errors, field::kLightGain);
        label(out, "veml_it", "Integration time");
        static constexpr std::pair<std::string_view, std::string_view> kTimeOptions[] = {
            {"auto", "Automatic"}, {"50ms", "50 ms"}, {"100ms", "100 ms"}, {"200ms", "200 ms"}, {"400ms", "400 ms"},
        };
        select(out, m.errors, field::kLightIntegration, sensors::light_integration_name(se.veml6031_integration),
               kTimeOptions);
        field_error(out, m.errors, field::kLightIntegration);
        out += "</section>";
    }
    if (m.microphone) {
        section(out, "Sound level (ICS-43434)",
                "A-weighted level over each message's interval and its loudest eighth of a second, in dB(A). "
                "Only these two numbers leave the board, never sound.");
        out += "<input type=\"hidden\" name=\"mic_form\" value=\"1\">";
        checkbox(out, field::kMic, se.ics43434, "On <span class=\"hint\">(off: microphone without clock, no "
                                                "sound level)</span>");
        label(out, "mic_rate", "Sample rate");
        static constexpr std::pair<std::string_view, std::string_view> kRateOptions[] = {
            {"16000", "16 kHz (sound up to 5 kHz, less power)"},
            {"48000", "48 kHz (sound up to 16 kHz)"},
        };
        const std::string rate = std::to_string(se.ics43434_rate_hz);
        select(out, m.errors, field::kMicRate, rate, kRateOptions);
        field_error(out, m.errors, field::kMicRate);
        label(out, "mic_offset", "Calibration offset", "(dB, -20.0 to 20.0; added to every level)");
        input(out, m.errors, "text", field::kMicOffset, sensors::format_offset_db(se.ics43434_offset_tenths_db).text,
              " maxlength=\"5\" inputmode=\"decimal\"");
        field_error(out, m.errors, field::kMicOffset);
        out += "</section>";
    }

    // --- MQTT broker ---
    section(out, "MQTT broker", mq.host.empty() ? "No broker set: values are not sent." : std::string_view{});
    out += "<input type=\"hidden\" name=\"mqtt_form\" value=\"1\">";
    label(out, "mqtt_host", "Broker", "(host name or IPv4 address; empty: off)");
    input(out, m.errors, "text", field::kMqttHost, mq.host.view(), " maxlength=\"63\" autocomplete=\"off\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kMqttHost);
    label(out, "mqtt_port", "Port");
    input(out, m.errors, "text", field::kMqttPort, std::to_string(mq.port), " maxlength=\"5\" inputmode=\"numeric\"");
    field_error(out, m.errors, field::kMqttPort);
    label(out, "mqtt_user", "User name");
    input(out, m.errors, "text", field::kMqttUser, mq.username.view(), " maxlength=\"63\" autocomplete=\"off\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kMqttUser);
    label(out, "mqtt_pass", "Password", m.mqtt_password_stored ? "(leave empty to keep the stored one)" : std::string_view{});
    input(out, m.errors, "password", field::kMqttPassword, {}, " autocomplete=\"off\" maxlength=\"63\"");
    field_error(out, m.errors, field::kMqttPassword);
    // Ticked when no login is stored (the password needs a user name, so an empty user name is
    // enough). The script disables both fields while it is ticked, and ticks it when both are
    // left empty.
    checkbox(out, field::kMqttNoPassword, mq.username.empty() && !m.mqtt_password_stored, "No user name or password");
    label(out, "mqtt_interval", "Send every", "(seconds, 5 to 3600)");
    input(out, m.errors, "text", field::kMqttInterval, std::to_string(mq.publish_interval_s),
          " maxlength=\"4\" inputmode=\"numeric\"");
    field_error(out, m.errors, field::kMqttInterval);
    // The diagnostic message (<base>/<id>/diag) carries the same values and is sent either way.
    checkbox(out, field::kStateMessage, mq.state_message, "Send the room values (state message)");

    const bool mqtt_advanced_error = error_for(m.errors, field::kMqttTopic) != nullptr ||
                                     error_for(m.errors, field::kHaPrefix) != nullptr;
    details(out, mqtt_advanced_error, "Topic, Home Assistant");
    out += "<label for=\"mqtt_topic\">Base topic <span class=\"hint\">(values go to &lt;base&gt;/";
    out += html_escape(m.device_id);
    out += "/state and /diag)</span></label>";
    input(out, m.errors, "text", field::kMqttTopic, mq.base_topic.view(), " maxlength=\"63\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kMqttTopic);
    checkbox(out, field::kHaDiscovery, mq.ha_discovery, "Home Assistant discovery");
    label(out, "ha_prefix", "Discovery prefix");
    input(out, m.errors, "text", field::kHaPrefix, mq.ha_prefix.view(), " maxlength=\"31\" autocapitalize=\"off\"");
    field_error(out, m.errors, field::kHaPrefix);
    out += "</details></section>";

    // --- Bluetooth tag scan ---
    section(out, "Bluetooth tag scan");
    checkbox(out, field::kTagScan, m.device == nullptr || m.device->tag_scan, "Listen for Find Hub tags");
    out += "</section>";

    out += "<div class=\"save\"><button type=\"submit\" id=\"save\">Save and restart</button></div></form>";

    if (!m.setup_only) {
        // --- Firmware update: forms of their own, outside the settings form ---
        // From a URL (the device downloads it, so it needs its Wi-Fi), or from a file on the phone.
        section(out, "Firmware update");
        // The running version is in the footer.
        out += "<div class=\"hint\">Only signed ClimaSense images are installed (climasense-X.Y.Z.bin of a release).</div>";
        out += "<form id=\"fwu\"><label for=\"fwurl\">From a URL <span class=\"hint\">(";
        out += m.wifi_connected ? "the device downloads it" : "needs the device on Wi-Fi";
        out += ")</span></label><div class=\"row\"><input type=\"text\" id=\"fwurl\" inputmode=\"url\" "
               "autocomplete=\"off\" autocapitalize=\"off\" maxlength=\"512\" "
               "placeholder=\"https://github.com/…/climasense-X.Y.Z.bin\">"
               "<button type=\"submit\" id=\"fwgo\">Download</button></div></form>";
        out += "<form id=\"fw\"><label for=\"fwfile\">From a file</label>"
               "<div class=\"row\"><input type=\"file\" id=\"fwfile\" accept=\".bin\" style=\"margin:0;flex:1;min-width:0\">"
               "<button type=\"submit\">Upload</button></div></form>";
        out += "<label class=\"chk\"><input type=\"checkbox\" id=\"fwforce\"><span>Install anyway <span class=\"hint\">"
               "(an older or the same version, or one that failed before)</span></span></label>";
        out += "<progress id=\"fwbar\" max=\"1\" value=\"0\" hidden></progress>";
        out += "<div id=\"fwmsg\" class=\"note ok\" style=\"margin:.8rem 0 0\" hidden></div></section>";
    }

    out += "<footer>Firmware ";
    out += html_escape(m.firmware_version);
    out += ", build ";
    out += html_escape(m.build_id);
    if (!m.board_revision.empty()) {
        out += ", board revision ";
        out += html_escape(m.board_revision);
    }
    out += ".";
    const auto show_cc = [&](const char *label, const board::CcRange &r) {
        if (!r.polls && !r.errors) return;
        out += "<br>USB sensing ";
        out += label;
        if (r.polls) out += " " + std::to_string(r.min_mv) + "-" + std::to_string(r.max_mv) + " mV";
        out += " (" + std::to_string(r.polls) + " polls, " + std::to_string(r.ambiguous)
               + " ambiguous, " + std::to_string(r.errors) + " errors)";
    };
    show_cc("before Wi-Fi", m.cc.startup);
    show_cc("since Wi-Fi start", m.cc.wifi);
    if (!m.previous_cc_withdrawal.empty()) {
        out += "<br>Previous USB shutdown " + html_escape(m.previous_cc_withdrawal);
    }
    out += "<br>This setup closes by itself after 10 minutes.</footer>";
    out += "<script>";
    out += kScript;
    if (!m.setup_only) {
        out += kUpdateScript;
    }
    out += "</script>";
    out += kTail;
    return out;
}

std::string render_saved_page(std::string_view display_name, std::string_view ssid)
{
    std::string out;
    out += kHead;
    out += "<header><h1>Saved</h1></header><div class=\"note ok\"><b>";
    out += html_escape(display_name);
    out += "</b> restarts now";
    if (!ssid.empty()) {
        out += " and joins <b>";
        out += html_escape(ssid);
        out += "</b>";
    }
    out += ".</div><section><div class=\"hint\">This setup network disappears; you can close this page and "
           "rejoin your usual Wi-Fi. If the device cannot join the network, hold its button for 3 seconds to "
           "open this setup again.</div></section>";
    out += kTail;
    return out;
}

}  // namespace portal
