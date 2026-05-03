const STORAGE_KEY = "gymWorldProfile";

function getProfile() {
  const rawProfile = localStorage.getItem(STORAGE_KEY);
  if (!rawProfile) return null;

  try {
    return JSON.parse(rawProfile);
  } catch (error) {
    localStorage.removeItem(STORAGE_KEY);
    return null;
  }
}

function saveProfile(profile) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
}

function requireAuth(pageName) {
  const profile = getProfile();
  if (!profile && pageName !== "auth") {
    window.location.href = "./index.html";
    return null;
  }
  return profile;
}

function getDeviceType() {
  const userAgent = navigator.userAgent.toLowerCase();
  if (/mobile|android|iphone|ipod|windows phone/i.test(userAgent)) {
    return "Мобильное устройство";
  }
  if (/ipad|tablet/i.test(userAgent)) {
    return "Планшет";
  }
  return "Компьютер";
}

async function getIpAndCity() {
  try {
    const response = await fetch("https://ipapi.co/json/");
    if (!response.ok) throw new Error("IP service error");
    const data = await response.json();
    return {
      ip: data.ip || "Недоступно",
      city: data.city || "Недоступно",
    };
  } catch (error) {
    return {
      ip: "Недоступно",
      city: "Недоступно",
    };
  }
}

function getGeoByPermission() {
  return new Promise((resolve) => {
    if (!navigator.geolocation) {
      resolve({
        status: "Геолокация не поддерживается",
        coordinates: "—",
      });
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        resolve({
          status: "Разрешено",
          coordinates: `${latitude.toFixed(5)}, ${longitude.toFixed(5)}`,
        });
      },
      () => {
        resolve({
          status: "Отклонено",
          coordinates: "Пользователь не предоставил доступ",
        });
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0,
      }
    );
  });
}

function fillStatsGrid(profile) {
  const statsGrid = document.getElementById("stats-grid");
  if (!statsGrid) return;

  const stats = [
    { label: "Имя", value: profile?.name || "—" },
    { label: "Email", value: profile?.email || "—" },
    { label: "Телефон", value: profile?.phone || "—" },
    { label: "Тип устройства", value: profile?.stats?.device || "—" },
    { label: "Город", value: profile?.stats?.city || "—" },
    { label: "IP-адрес", value: profile?.stats?.ip || "—" },
    { label: "Геолокация", value: profile?.stats?.geoStatus || "—" },
    { label: "Координаты", value: profile?.stats?.geoCoordinates || "—" },
  ];

  statsGrid.innerHTML = stats
    .map(
      (stat) => `
      <article class="glass-card">
        <p class="stat-label">${stat.label}</p>
        <h3>${stat.value}</h3>
      </article>
    `
    )
    .join("");
}

function updateWelcome(profile) {
  const welcomeTitle = document.getElementById("welcome-title");
  if (!welcomeTitle) return;
  const name = profile?.name ? profile.name : "спортсмен";
  welcomeTitle.textContent = `Добро пожаловать, ${name}!`;
}

function setupLogout() {
  const logoutButton = document.getElementById("logout");
  if (!logoutButton) return;

  logoutButton.addEventListener("click", () => {
    localStorage.removeItem(STORAGE_KEY);
    window.location.href = "./index.html";
  });
}

async function collectStatistics(profile, includeGeoPermission) {
  const [ipAndCity, geo] = await Promise.all([
    getIpAndCity(),
    includeGeoPermission
      ? getGeoByPermission()
      : Promise.resolve({
          status: "Без запроса",
          coordinates: "—",
        }),
  ]);

  return {
    ...profile,
    stats: {
      device: getDeviceType(),
      city: ipAndCity.city,
      ip: ipAndCity.ip,
      geoStatus: geo.status,
      geoCoordinates: geo.coordinates,
      collectedAt: new Date().toISOString(),
    },
  };
}

function bootstrapAuthPage() {
  const authForm = document.getElementById("auth-form");
  if (!authForm) return;

  authForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(authForm);
    const profileBase = {
      name: String(formData.get("name") || "").trim(),
      email: String(formData.get("email") || "").trim(),
      phone: String(formData.get("phone") || "").trim(),
    };

    const consentCheckbox = document.getElementById("stats-consent");
    const hasConsent = Boolean(consentCheckbox?.checked);
    const finalProfile = await collectStatistics(profileBase, hasConsent);
    saveProfile(finalProfile);
    window.location.href = "./home.html";
  });
}

function bootstrapHomePage() {
  const profile = requireAuth("home");
  if (!profile) return;

  updateWelcome(profile);
  fillStatsGrid(profile);

  const refreshButton = document.getElementById("collect-stats-btn");
  if (!refreshButton) return;

  refreshButton.addEventListener("click", async () => {
    const updatedProfile = await collectStatistics(profile, true);
    saveProfile(updatedProfile);
    fillStatsGrid(updatedProfile);
  });
}

function bootstrapWorkoutsPage() {
  requireAuth("workouts");
}

function bootstrap() {
  const page = document.body.dataset.page;
  if (page === "auth") {
    bootstrapAuthPage();
  } else if (page === "home") {
    bootstrapHomePage();
  } else if (page === "workouts") {
    bootstrapWorkoutsPage();
  }

  setupLogout();
}

bootstrap();
