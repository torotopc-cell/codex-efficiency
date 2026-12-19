-- Invoke from a trusted local client test after layout settles.
-- Entries are {id, guiObject}. Keep this helper outside production.
return function(entries, viewport, checks)
    local elements = {}
    local used = {}
    for _, entry in ipairs(entries) do
        local id, obj = entry[1], entry[2]
        assert(type(id) == "string" and not used[id], "invalid or duplicate probe ID")
        used[id] = true
        if obj and obj:IsA("GuiObject") then
            local visible, aligned, screen = true, true, false
            local cursor = obj
            while cursor do
                if cursor:IsA("GuiObject") then
                    visible = visible and cursor.Visible
                    aligned = aligned and cursor.AbsoluteRotation == 0
                elseif cursor:IsA("ScreenGui") then
                    visible = visible and cursor.Enabled
                    screen = cursor.Parent ~= nil
                    break
                end
                cursor = cursor.Parent
            end
            if screen then
                local p, s = obj.AbsolutePosition, obj.AbsoluteSize
                local item = {visible=visible, axis_aligned=aligned, rect={p.X,p.Y,s.X,s.Y}}
                if obj:IsA("TextLabel") or obj:IsA("TextButton") then
                    item.text_fits = obj.TextFits
                end
                elements[id] = item
            end
        end
    end
    return {viewport=viewport, elements=elements, checks=checks}
end
