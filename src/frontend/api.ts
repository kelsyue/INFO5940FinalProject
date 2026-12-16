export function client(csrf: string, expired: () => void) {
  return async function request<T>(
    path: string,
    method = "GET",
    body?: unknown,
  ): Promise<T> {
    const r = await fetch("/api/v1/" + path, {
      method,
      headers: { "content-type": "application/json", "x-csrf": csrf },
      body: JSON.stringify(body),
      cache: "no-store",
    });
    if (r.status === 401) expired();
    const data = await r.json();
    if (!r.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item: { loc?: (string | number)[]; msg?: string }) => `${item.loc?.slice(2).join(" · ") || "Trip"}: ${item.msg || "Invalid value"}`).join("; ")
        : data.detail;
      throw Error(typeof detail === "string" ? detail : "Request failed. Retry.");
    }
    return data;
  };
}
export type Api = ReturnType<typeof client>;
