export interface AuthUser {
  id: number;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
}

export interface ApiErrorPayload {
  status: number;
  detail: string;
  retryAfter?: number | null;
}

export class ApiRequestError extends Error {
  status: number;
  detail: string;
  retryAfter?: number | null;

  constructor(payload: ApiErrorPayload) {
    super(payload.detail);
    this.status = payload.status;
    this.detail = payload.detail;
    this.retryAfter = payload.retryAfter ?? null;
  }
}

export function useApi() {
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;

  const accessToken = useState<string | null>("pl_access_token", () => {
    if (import.meta.client) {
      return localStorage.getItem("pl_access_token");
    }
    return null;
  });

  const currentUser = useState<AuthUser | null>("pl_user", () => {
    if (import.meta.client) {
      const raw = localStorage.getItem("pl_user");
      return raw ? JSON.parse(raw) : null;
    }
    return null;
  });

  function setSession(access: string, user: AuthUser) {
    accessToken.value = access;
    currentUser.value = user;
    if (import.meta.client) {
      localStorage.setItem("pl_access_token", access);
      localStorage.setItem("pl_user", JSON.stringify(user));
    }
  }

  function clearSession() {
    accessToken.value = null;
    currentUser.value = null;
    if (import.meta.client) {
      localStorage.removeItem("pl_access_token");
      localStorage.removeItem("pl_user");
    }
  }

  async function apiFetch<T = any>(
    path: string,
    options: RequestInit & { auth?: boolean } = {}
  ): Promise<T> {
    const { auth = true, headers = {}, ...rest } = options;
    const reqHeaders = new Headers(headers);

    if (auth && accessToken.value) {
      reqHeaders.set("Authorization", `Bearer ${accessToken.value}`);
    }

    const isFormData = typeof FormData !== "undefined" && rest.body instanceof FormData;
    if (!isFormData && !reqHeaders.has("Content-Type") && rest.body) {
      reqHeaders.set("Content-Type", "application/json");
    }

    const response = await fetch(`${apiBase}${path}`, {
      ...rest,
      headers: reqHeaders,
    });

    if (response.status === 401 && auth) {
      clearSession();
      if (import.meta.client) {
        navigateTo("/login");
      }
      throw new ApiRequestError({ status: 401, detail: "Sessão expirada. Faça login novamente." });
    }

    if (!response.ok) {
      let detail = `Erro HTTP ${response.status}`;
      let retryAfter: number | null = null;
      try {
        const data = await response.json();
        detail = data.detail || JSON.stringify(data);
        retryAfter = data.retry_after ?? null;
      } catch {
        // mantém detail padrão
      }
      throw new ApiRequestError({ status: response.status, detail, retryAfter });
    }

    if (response.status === 204) {
      return null as T;
    }

    return (await response.json()) as T;
  }

  async function downloadPdf(versionId: string, filename = "relatorio-processlens.pdf") {
    const reqHeaders = new Headers();
    if (accessToken.value) {
      reqHeaders.set("Authorization", `Bearer ${accessToken.value}`);
    }
    const response = await fetch(`${apiBase}/analyses/${versionId}/export/?format=pdf`, {
      headers: reqHeaders,
    });
    if (!response.ok) {
      throw new ApiRequestError({
        status: response.status,
        detail: "Não foi possível exportar o relatório em PDF.",
      });
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  return {
    apiBase,
    accessToken,
    currentUser,
    setSession,
    clearSession,
    apiFetch,
    downloadPdf,
  };
}
