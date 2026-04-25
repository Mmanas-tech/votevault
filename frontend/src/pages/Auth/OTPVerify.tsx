import { OTPStep } from "../../components/VotingFlow/OTPStep";
import { authApi } from "../../api/auth.api";
import { useAuthStore } from "../../store/authStore";
import { useNavigate } from "react-router-dom";

export default function OTPVerify() {
  const { setTokens } = useAuthStore();
  const navigate = useNavigate();

  return (
    <main className="grid min-h-screen place-items-center px-4">
      <OTPStep
        onVerify={async (otp) => {
          const res = await authApi.verifyOtp(otp);
          setTokens(res.data.access_token);
          navigate("/auth/face");
        }}
      />
    </main>
  );
}
