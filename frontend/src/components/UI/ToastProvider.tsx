import { Toaster } from "react-hot-toast";

export function ToastProvider() {
  return <Toaster position="top-right" toastOptions={{ style: { background: "#1C1C28", color: "#F0F0FF" } }} />;
}
