import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import { Page } from "./Page";
import type { Lang } from "./text";

export const render = (lang: Lang) => renderToString(<StrictMode><Page lang={lang} /></StrictMode>);
