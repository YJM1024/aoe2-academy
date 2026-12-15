import {
  isValidElement,
  useState,
  type ReactNode as Node,
  type CSSProperties,
  useRef,
  useEffect,
} from "react";
import { Castle, X, ChevronDown } from "lucide-react";
import "./system.css";
type Tone = "brand" | "quiet" | "blue" | "red" | "gold" | "normal";
type Size = "sm" | "md" | "lg";
type Slot = { children?: Node };
export function Theme({
  children,
  accent,
  density = 1,
}: { accent?: string; density?: number } & Slot) {
  return (
    <div
      className="theme"
      style={{ "--brand": accent, "--density": density } as CSSProperties}
    >
      {children}
    </div>
  );
}
export function Shell({
  nav,
  actions,
  children,
}: Slot & { nav: Node; actions?: Node }) {
  return (
    <>
      <header>
        <div className="logo">
          <Castle size={26} strokeWidth={2.3} />
          <b>帝国学院</b>
        </div>
        <nav>{nav}</nav>
        <div className="actions">{actions}</div>
      </header>
      <main>{children}</main>
    </>
  );
}
export function Split({
  children,
  aside,
  expanded,
}: Slot & { aside: Node; expanded?: boolean }) {
  return (
    <div
      className={expanded ? "split expanded" : "split"}
      style={aside ? undefined : { gridTemplateColumns: "1fr" }}
    >
      <section className="workspace">{children}</section>
      {aside && <aside>{aside}</aside>}
    </div>
  );
}
export function Stack({
  children,
  gap = 12,
  flow = "column",
  align = "stretch",
  wrap = false,
  grow = false,
  pad = 0,
}: Slot & {
  gap?: number;
  flow?: "row" | "column";
  align?: "center" | "stretch" | "start" | "end";
  wrap?: boolean;
  grow?: boolean;
  pad?: number;
}) {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: flow,
        alignItems: align,
        gap,
        flexWrap: wrap ? "wrap" : undefined,
        padding: pad,
        flex: grow ? "1" : undefined,
        minWidth: 0,
        minHeight: 0,
      }}
    >
      {children}
    </div>
  );
}
export function Row({
  children,
  ...rest
}: Omit<Parameters<typeof Stack>[0], "flow">) {
  return (
    <Stack flow="row" align="center" {...rest}>
      {children}
    </Stack>
  );
}
export function Space() {
  return <span className="space" />;
}
export function Scroll({ children, focusKey }: Slot & { focusKey?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current?.querySelector<HTMLElement>('[data-current="true"]');
    if (el && ref.current)
      ref.current.scrollTop = el.offsetTop - ref.current.clientHeight * 0.22;
  }, [focusKey]);
  return (
    <div className="scroll" ref={ref}>
      {children}
    </div>
  );
}
export function Panel({
  children,
  active = false,
  pad = 16,
  onClick,
  label,
}: Slot & {
  active?: boolean;
  pad?: number;
  onClick?: () => void;
  label?: string;
}) {
  const cls = "panel" + (active ? " active" : "");
  return onClick ? (
    <button
      aria-label={label}
      className={cls}
      data-current={active}
      style={{ padding: pad }}
      onClick={onClick}
    >
      {children}
    </button>
  ) : (
    <section style={{ padding: pad }} className={cls}>
      {children}
    </section>
  );
}
export function Text({
  children,
  tone = "normal",
  size = "md",
  bold,
  mono,
}: Slot & { size?: Size | "xl"; tone?: Tone; bold?: boolean; mono?: boolean }) {
  return (
    <span
      className={[
        "txt",
        tone,
        size,
        bold ? "bold" : "",
        mono ? "mono" : "",
      ].join(" ")}
    >
      {children}
    </span>
  );
}
export function Chip({ children, tone = "quiet" }: Slot & { tone?: Tone }) {
  return <span className={"chip " + tone}>{children}</span>;
}
export function Button({
  children,
  label,
  onClick,
  active,
  variant = "plain",
  size = "md",
  disabled,
}: Slot & {
  label: string;
  onClick: () => void;
  active?: boolean;
  variant?: "plain" | "solid" | "frame" | "glass";
  size?: Size;
  disabled?: boolean;
}) {
  return (
    <button
      type="button"
      className={[
        "btn",
        size,
        variant,
        isValidElement(children) ? "iconOnly" : "",
      ].join(" ")}
      aria-label={label}
      title={label}
      aria-pressed={active}
      disabled={disabled}
      onClick={onClick}
    >
      {children ?? label}
    </button>
  );
}
export function Select({
  label,
  value,
  items,
  onChange,
}: {
  label: string;
  value: string;
  items: readonly (readonly [string, string])[];
  onChange: (v: string) => void;
}) {
  return (
    <label className="select">
      <select
        aria-label={label}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {items.map(([k, v]) => (
          <option key={k} value={k}>
            {v}
          </option>
        ))}
      </select>
      <ChevronDown size={14} />
    </label>
  );
}
export function Field({
  label,
  value,
  onChange,
  placeholder,
  onSubmit,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
  onSubmit?: () => void;
}) {
  return (
    <input
      className="field"
      aria-label={label}
      placeholder={placeholder ?? label}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      onKeyDown={(e) => {
        if (e.key === "Enter" && !e.nativeEvent.isComposing) onSubmit?.();
      }}
    />
  );
}
export function Rule() {
  return <hr />;
}
export function Dialog({
  title,
  children,
  close,
}: Slot & { title: string; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog ref={ref} onCancel={close} aria-label={title}>
      <Stack gap={18}>
        <Row>
          <Text bold size="lg">
            {title}
          </Text>
          <Space />
          <Button label="关闭" onClick={close}>
            <X size={18} />
          </Button>
        </Row>
        {children}
      </Stack>
    </dialog>
  );
}
export function Empty({ children }: Slot) {
  return <div className="empty">{children}</div>;
}
export function Disclosure({ title, children }: Slot & { title: string }) {
  return (
    <details>
      <summary>{title}</summary>
      {children}
    </details>
  );
}
export function Grid({ children, min = 270 }: Slot & { min?: number }) {
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns:
          "repeat(auto-fit,minmax(min(100%, " + min + "px),1fr))",
        gap: 16,
      }}
    >
      {children}
    </div>
  );
}
export function Retained({ active, children }: Slot & { active: boolean }) {
  const [mounted, keep] = useState(active);
  useEffect(() => {
    if (active) keep(true);
  }, [active]);
  return mounted || active ? <div hidden={!active}>{children}</div> : null;
}
