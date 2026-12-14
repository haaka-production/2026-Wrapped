import { StatePanel } from "@/components/ui/StatePanel";

export default function NotFound() {
  return (
    <StatePanel
      eyebrow="Error 404"
      title="That page doesn't exist."
      body="The requested TechRap page could not be found."
      action={{ href: "/", label: "Back to home" }}
    />
  );
}
