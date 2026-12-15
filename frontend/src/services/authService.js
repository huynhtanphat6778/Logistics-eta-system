// Quản lý phiên đăng nhập phía client (localStorage) cho Control Tower.
const SESSION_KEY = "logistics_eta_session";
const USERS_KEY = "logistics_eta_users";

const DEMO_USER = {
  id: "demo-dispatcher",
  fullName: "Minh Anh",
  email: "dispatcher@logistics-eta.vn",
  company: "Saigon Express Logistics",
  role: "Điều phối viên",
  avatarInitials: "MA",
};

function getInitials(name) {
  const parts = String(name || "")
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (parts.length === 0) return "LG";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function readUsers() {
  try {
    const raw = localStorage.getItem(USERS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function getCurrentUser() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function loginDemo() {
  localStorage.setItem(SESSION_KEY, JSON.stringify(DEMO_USER));
  return DEMO_USER;
}

export function loginUser({ email, password }) {
  const normalizedEmail = String(email || "")
    .trim()
    .toLowerCase();
  if (!normalizedEmail || !password) {
    throw new Error("Vui lòng nhập đầy đủ email và mật khẩu.");
  }

  if (normalizedEmail === DEMO_USER.email && password === "123456") {
    return loginDemo();
  }

  const users = readUsers();
  const matched = users.find((u) => u.email.toLowerCase() === normalizedEmail);
  if (!matched) {
    throw new Error("Không tìm thấy tài khoản với email này. Bạn có thể đăng ký mới hoặc dùng tài khoản Demo.");
  }
  if (matched.password !== password) {
    throw new Error("Mật khẩu không chính xác.");
  }

  const sessionUser = {
    id: matched.id,
    fullName: matched.fullName,
    email: matched.email,
    company: matched.company,
    role: matched.role,
    avatarInitials: getInitials(matched.fullName),
  };
  localStorage.setItem(SESSION_KEY, JSON.stringify(sessionUser));
  return sessionUser;
}

export function registerUser({ fullName, email, company, role, password }) {
  const cleanName = String(fullName || "").trim();
  const normalizedEmail = String(email || "")
    .trim()
    .toLowerCase();
  const cleanCompany = String(company || "").trim() || "Đội xe TP.HCM";

  if (!cleanName || !normalizedEmail || !password) {
    throw new Error("Vui lòng điền đầy đủ thông tin bắt buộc.");
  }
  if (password.length < 6) {
    throw new Error("Mật khẩu cần tối thiểu 6 ký tự.");
  }

  const users = readUsers();
  if (users.some((u) => u.email.toLowerCase() === normalizedEmail) || normalizedEmail === DEMO_USER.email) {
    throw new Error("Email này đã được đăng ký. Vui lòng chuyển sang tab Đăng nhập.");
  }

  const newUser = {
    id: `user-${Date.now()}`,
    fullName: cleanName,
    email: normalizedEmail,
    company: cleanCompany,
    role: role || "Điều phối viên",
    password,
  };

  localStorage.setItem(USERS_KEY, JSON.stringify([...users, newUser]));

  const sessionUser = {
    id: newUser.id,
    fullName: newUser.fullName,
    email: newUser.email,
    company: newUser.company,
    role: newUser.role,
    avatarInitials: getInitials(newUser.fullName),
  };
  localStorage.setItem(SESSION_KEY, JSON.stringify(sessionUser));
  return sessionUser;
}

export function logoutUser() {
  localStorage.removeItem(SESSION_KEY);
}
