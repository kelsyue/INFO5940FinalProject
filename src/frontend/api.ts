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
    if (!r.ok) throw Error(data.detail || "Request failed. Retry.");
    return data;
  };
}
export type Api = ReturnType<typeof client>;
