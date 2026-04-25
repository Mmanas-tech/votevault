import { useNavigate } from "react-router-dom";
import { FaceStep } from "../../components/VotingFlow/FaceStep";
import { authApi } from "../../api/auth.api";
import { useAuthStore } from "../../store/authStore";

export default function FaceVerify() {
  const navigate = useNavigate();
  const { setBiometricToken } = useAuthStore();

  return (
    <main className="grid min-h-screen place-items-center px-4">
      <FaceStep
        onVerify={async (img) => {
          const res = await authApi.verifyFace(img);
          setBiometricToken(res.data.biometric_token);
          navigate("/vote");
        }}
      />
    </main>
  );
}
