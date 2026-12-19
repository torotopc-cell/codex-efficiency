local probe = dofile("skills/codex-efficiency-plus/scripts/studio_probe.luau")
local function isa(self, t) return self.kind == t or (t=="GuiObject" and self.kind=="TextLabel") end
local screen={kind="ScreenGui", Enabled=true, IsA=isa, Parent={}}
local label={kind="TextLabel", IsA=isa, Visible=true, Parent=screen, AbsoluteRotation=0,
    AbsolutePosition={X=12,Y=16},AbsoluteSize={X=100,Y=50},TextFits=false}
local function run()
    return probe({{"button",label},{"missing",nil}},{0,0,800,600},{}).elements
end
local r=run()
assert(r.button.visible and r.button.rect[1]==12 and r.button.text_fits==false and r.missing==nil)
screen.Enabled=false
assert(not run().button.visible)
label.AbsoluteRotation=5
assert(not run().button.axis_aligned)
screen.Parent=nil
assert(run().button==nil)
print("probe mock passed")
