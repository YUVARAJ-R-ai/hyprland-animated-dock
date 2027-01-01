-- Neovim in the world's colours, and open windows follow a switch. Load it last: dofile(<this file>).
local dir = (vim.env.XDG_CONFIG_HOME or vim.env.HOME .. '/.config') .. '/os-rise'
vim.opt.runtimepath:append(dir .. '/current/nvim')
local function paint()
  if vim.uv.fs_stat(dir .. '/current/nvim/colors/os-rise.lua') then pcall(vim.cmd.colorscheme, 'os-rise') end
end
paint()
-- The kernel tells us when `current` is swapped: nothing polls.
local watch = vim.uv.new_fs_event()
if watch then
  watch:start(dir, {}, function(err, name)
    if not err and name == 'current' then vim.schedule(paint) end
  end)
end
