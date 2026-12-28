import { StrictMode } from "react";
import { hydrateRoot } from "react-dom/client";
import { Page } from "./Page";
import "./style.css";

hydrateRoot(
  document.getElementById("page")!,
  <StrictMode><Page lang={document.documentElement.lang === "ru" ? "ru" : "en"} /></StrictMode>,
);
