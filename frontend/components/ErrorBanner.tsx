interface ErrorBannerProps {
  message: string;
}

export default function ErrorBanner({ message }: ErrorBannerProps) {
  return (
    <p className="error" role="alert">
      {message}
    </p>
  );
}
