import { createContext } from "react";
export const MapInteraction = createContext<{
  active?: string;
  select: (id: string) => void;
}>({ select: () => {} });
