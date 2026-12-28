// core/templates/core/_app.js (index.html에 포함된다)
// 서버에 저장하지 않고 이 화면의 메모리에만 둔다. 모델과 사이트에서 온 글은 textContent로만 넣는다.
const $ = (id) => document.getElementById(id);
const form = $("access-form");
const uploadForm = $("upload-form");
const jobForm = $("job-form");
const STATUS = { confirmed: "근거 확인됨", weak: "근거 약함", unchecked: "판정 안 함" };
const TYPE = { required: "필수", preferred: "우대" };
let skills = [];
let links = [];
let hasResult = false;
let current = 1;

function element(tag, properties, ...children) {
  const node = Object.assign(document.createElement(tag), properties);
  node.append(...children);
  return node;
}

function canGo(step) {
  if (step === 1) return true;
  if (step === 4) return hasResult;
  return skills.length > 0;
}

function goTo(step) {
  if (!canGo(step)) return;
  current = step;
  document.querySelectorAll("[data-step]").forEach((section) => {
    section.hidden = Number(section.dataset.step) !== step;
  });
  $("job-messages").hidden = step < 3;
  updateSteps();
  document.querySelector(`[data-step="${step}"] h2`).focus();
  window.scrollTo(0, 0);
}

function updateSteps() {
  document.querySelectorAll(".steps button").forEach((button) => {
    const step = Number(button.dataset.go);
    button.disabled = !canGo(step);
    button.toggleAttribute("aria-current", step === current);
  });
}

document.querySelectorAll("[data-go]").forEach((button) => {
  button.addEventListener("click", () => goTo(Number(button.dataset.go)));
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  $("access-result").textContent = "확인 중입니다.";
  try {
    const res = await fetch(form.action, { method: "POST", body: new FormData(form) });
    if (!res.ok) { $("access-result").textContent = "비밀번호가 틀렸습니다."; return; }
  } catch {
    $("access-result").textContent = "요청에 실패했습니다.";
    return;
  }
  $("gate").hidden = true;
  $("app").hidden = false;
  goTo(1);
});

function resetResult() {
  hasResult = false;
  updateSteps();
}

function renderSkills() {
  $("skill-list").replaceChildren(...skills.map((skill, index) => {
    const check = element("input", { type: "checkbox", checked: skill.included, ariaLabel: "포함" });
    check.addEventListener("change", () => { skill.included = check.checked; resetResult(); });
    const name = element("input", { type: "text", value: skill.name, ariaLabel: "기술 이름" });
    name.addEventListener("input", () => { skill.name = name.value; resetResult(); });
    const remove = element("button", { type: "button", textContent: "삭제" });
    remove.addEventListener("click", () => { skills.splice(index, 1); resetResult(); renderSkills(); });
    const badge = element("span", {
      className: skill.evidence_status === "weak" ? "badge weak" : "badge",
      textContent: STATUS[skill.evidence_status] || "직접 추가",
    });
    const evidence = element("div", { className: "evidence", textContent: skill.evidence || "" });
    return element("li", {}, check, name, badge, remove, evidence);
  }));
}

$("add-skill-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = $("new-skill");
  const name = input.value.trim();
  if (!name) return;
  skills.push({ name, evidence: null, evidence_status: null, included: true });
  input.value = "";
  resetResult();
  renderSkills();
});

// 비밀번호와 CSRF 토큰을 붙여 보낸다.
async function post(url, data) {
  data.set("access_password", $("access_password").value);
  data.set("csrfmiddlewaretoken", form.elements.csrfmiddlewaretoken.value);
  try {
    const res = await fetch(url, { method: "POST", body: data });
    if (res.status === 403) return { error: "접속 비밀번호를 확인해 주세요. 새로고침 후 다시 입력해 주세요.", stop: true };
    return await res.json();
  } catch {
    return { error: "요청에 실패했습니다." };
  }
}

function formData(fields) {
  const data = new FormData();
  Object.entries(fields).forEach(([key, value]) => data.set(key, value));
  return data;
}

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const status = $("upload-status");
  const data = new FormData(uploadForm);
  if (data.get("portfolio").size > 4400000) {
    status.textContent = "파일은 4.4MB 이하여야 합니다.";
    return;
  }
  const button = uploadForm.querySelector("button");
  button.disabled = true;
  status.textContent = "분석 중입니다. 처음에는 30초 가까이 걸릴 수 있습니다.";
  const body = await post(uploadForm.action, data);
  button.disabled = false;
  if (!body.skills) { status.textContent = body.error || "업로드에 실패했습니다."; return; }
  status.textContent = "";
  skills = body.skills.map((skill) => ({ ...skill, included: true }));
  $("upload-notice").textContent = body.notice || "";
  $("upload-text").textContent = body.text;
  resetResult();
  renderSkills();
  if (!skills.length) { $("upload-notice").textContent = "기술을 찾지 못했습니다. 직접 추가해 주세요."; }
  showReview();
});

// 추출한 기술이 없어도 직접 추가할 수 있게 확인 화면은 연다.
function showReview() {
  current = 2;
  document.querySelectorAll("[data-step]").forEach((section) => { section.hidden = section.dataset.step !== "2"; });
  $("job-messages").hidden = true;
  updateSteps();
}

function renderLinks() {
  $("link-list").replaceChildren(...links.map((link, index) => {
    const remove = element("button", { type: "button", textContent: "삭제" });
    remove.addEventListener("click", () => {
      links.splice(index, 1);
      $("link-status").textContent = "";
      resetResult();
      renderLinks();
    });
    return element("li", {}, element("div", {}, element("span", { textContent: link }), remove));
  }));
}

// 입력한 링크를 목록에 넣는다. 넣지 못하면 이유를 보이고 false.
function addLink() {
  const input = $("job-link");
  const link = input.value.trim();
  const status = $("link-status");
  status.textContent = "";
  if (!link) return true;
  if (links.includes(link)) { status.textContent = "이미 추가한 링크입니다."; return false; }
  if (links.length >= 5) { status.textContent = "링크는 5개까지 추가할 수 있습니다."; return false; }
  links.push(link);
  input.value = "";
  resetResult();
  renderLinks();
  return true;
}

$("add-link-form").addEventListener("submit", (event) => {
  event.preventDefault();
  addLink();
});

function skillItems(title, items, describe) {
  const list = element("ul", { className: "items" }, ...items.map((skill) => {
    const item = element("li", {}, `${skill.name} (${TYPE[skill.type]})`);
    const detail = describe && describe(skill);
    if (detail) item.append(detail);
    return item;
  }));
  if (!items.length) list.append(element("li", { textContent: "없음" }));
  return [element("h4", { textContent: title }), list];
}

function companyCard(company) {
  const card = element("div", { className: "card" }, element("h3", { textContent: company.label }));
  if (company.excluded_reason) {
    card.append(element("p", { textContent: company.excluded_reason }));
    return card;
  }
  const fill = element("span", {});
  fill.style.width = `${company.rate}%`;
  card.append(
    element("p", { className: "rate", textContent: `${company.rate}%` }),
    element("div", { className: "bar" }, fill),
    ...skillItems("준비된 기술", company.matched),
    ...skillItems("부족한 기술", company.missing, (skill) =>
      element("div", { className: "evidence", textContent: `공고: ${skill.evidence}` })),
    ...skillItems("이력서에 강조할 기술", company.highlights, (skill) => {
      const line = element("div", { className: "evidence", textContent: `내 포트폴리오: ${skill.evidence}` });
      if (skill.evidence_status === "weak") line.append(element("span", { className: "weak", textContent: " 근거 약함" }));
      return line;
    }),
  );
  return card;
}

function renderResults(data) {
  $("company-list").replaceChildren(...data.companies.map(companyCard));
  const summary = data.missing_summary.map((entry) =>
    element("li", { textContent: `${entry.name} ${entry.count}곳` }));
  $("missing-summary").replaceChildren(...(summary.length ? summary : [element("li", { textContent: "없음" })]));
}

jobForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const status = $("job-status");
  const errors = $("job-errors");
  const addError = (text) => errors.append(element("li", { textContent: text }));
  errors.replaceChildren();
  resetResult();
  if (!addLink()) return;  // 입력칸에 남은 링크도 함께 비교한다.
  const mine = skills.filter((skill) => skill.included && skill.name.trim());
  if (!mine.length) { status.textContent = "비교할 내 기술을 하나 이상 선택해 주세요."; return; }
  if (!links.length) { status.textContent = "공고 링크를 하나 이상 추가해 주세요."; return; }

  const button = jobForm.querySelector("button");
  button.disabled = true;  // 중복 호출 방지
  const companies = [];
  for (const [index, link] of links.entries()) {
    status.textContent = `${index + 1}/${links.length} 공고를 읽는 중입니다.`;
    const body = await post("{% url 'job_analyze' %}", formData({ link }));
    if (body.stop) { status.textContent = body.error; button.disabled = false; return; }
    if (body.error) { addError(`${index + 1}번째 링크: ${body.error}`); continue; }
    if (body.notice) addError(`${index + 1}번째 링크: ${body.notice}`);
    companies.push({ label: body.label || `공고 ${index + 1}`, skills: body.skills });
  }
  if (!companies.length) {
    status.textContent = "비교할 수 있는 공고가 없습니다.";
  } else {
    const body = await post("{% url 'compare' %}", formData({
      portfolio_skills: JSON.stringify(mine),
      companies: JSON.stringify(companies),
    }));
    status.textContent = body.error || "";
    if (!body.error) {
      renderResults(body);
      hasResult = true;
      if (current === 3) goTo(4);
      else updateSteps();
    }
  }
  button.disabled = false;
});
