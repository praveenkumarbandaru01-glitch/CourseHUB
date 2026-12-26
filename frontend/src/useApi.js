import { useEffect, useState } from "react";
import api from "./api";

export default function useApi(url, params) {
  const [state, setState] = useState({ data: null, error: "" });
  const key = JSON.stringify(params);
  useEffect(() => {
    let current = true;
    setState({ data: null, error: "" });
    api.get(url, { params })
      .then(({ data }) => current && setState({ data, error: "" }))
      .catch(() => current && setState({ data: null, error: "Could not load this page." }));
    return () => { current = false; };
  }, [url, key]);
  return state;
}
