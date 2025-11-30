-- ЖАР Language Server v2.3.0 - Neovim Configuration
-- Поставете този файл в ~/.config/nvim/lua/zhar.lua
-- и добавете require('zhar') в init.lua

local M = {}

-- Проверка за nvim-lspconfig
local has_lspconfig, lspconfig = pcall(require, 'lspconfig')
if not has_lspconfig then
    vim.notify('ЖАР LSP: nvim-lspconfig не е инсталиран!', vim.log.levels.ERROR)
    return M
end

local configs = require('lspconfig.configs')
local util = require('lspconfig.util')

-- Регистриране на ЖАР LSP ако не съществува
if not configs.zhar_lsp then
    configs.zhar_lsp = {
        default_config = {
            cmd = { 'zhar_lsp' },
            filetypes = { 'zhar' },
            root_dir = util.root_pattern('.git', 'zhar.toml', 'zpm.toml'),
            single_file_support = true,
            settings = {},
        },
        docs = {
            description = [[
ЖАР Language Server - LSP сървър за българския език за програмиране ЖАР.

Функции:
- Autocomplete с български ключови думи
- Diagnostics с български съобщения
- Hover информация
- Go to definition
- Find references
- Rename symbol
- Document formatting
- Code actions

Инсталация:
1. Копирайте zhar_lsp в PATH
2. Добавете require('zhar') в init.lua
]],
            default_config = {
                root_dir = [[root_pattern(".git", "zhar.toml", "zpm.toml")]],
            },
        },
    }
end

-- On attach функция с keybindings
local function on_attach(client, bufnr)
    -- Helper за keymaps
    local function map(mode, lhs, rhs, desc)
        vim.keymap.set(mode, lhs, rhs, { buffer = bufnr, desc = desc })
    end

    -- Навигация
    map('n', 'gd', vim.lsp.buf.definition, 'Отиди на дефиниция')
    map('n', 'gD', vim.lsp.buf.declaration, 'Отиди на декларация')
    map('n', 'gr', vim.lsp.buf.references, 'Намери референции')
    map('n', 'gi', vim.lsp.buf.implementation, 'Отиди на имплементация')
    map('n', 'gt', vim.lsp.buf.type_definition, 'Отиди на тип дефиниция')

    -- Информация
    map('n', 'K', vim.lsp.buf.hover, 'Покажи документация')
    map('n', '<C-k>', vim.lsp.buf.signature_help, 'Покажи сигнатура')
    map('i', '<C-k>', vim.lsp.buf.signature_help, 'Покажи сигнатура')

    -- Рефакторинг
    map('n', '<leader>rn', vim.lsp.buf.rename, 'Преименувай символ')
    map('n', '<leader>ca', vim.lsp.buf.code_action, 'Code actions')
    map('v', '<leader>ca', vim.lsp.buf.code_action, 'Code actions')

    -- Форматиране
    map('n', '<leader>f', function()
        vim.lsp.buf.format({ async = true })
    end, 'Форматирай документа')

    -- Diagnostics
    map('n', '<leader>e', vim.diagnostic.open_float, 'Покажи грешка')
    map('n', '[d', vim.diagnostic.goto_prev, 'Предишна грешка')
    map('n', ']d', vim.diagnostic.goto_next, 'Следваща грешка')
    map('n', '<leader>q', vim.diagnostic.setloclist, 'Списък с грешки')

    -- Workspace
    map('n', '<leader>wa', vim.lsp.buf.add_workspace_folder, 'Добави workspace папка')
    map('n', '<leader>wr', vim.lsp.buf.remove_workspace_folder, 'Премахни workspace папка')
    map('n', '<leader>wl', function()
        print(vim.inspect(vim.lsp.buf.list_workspace_folders()))
    end, 'Покажи workspace папки')

    -- Symbols
    map('n', '<leader>ds', vim.lsp.buf.document_symbol, 'Символи в документа')
    map('n', '<leader>ws', vim.lsp.buf.workspace_symbol, 'Символи в workspace')

    -- Форматиране при запазване (по желание)
    if client.supports_method('textDocument/formatting') then
        vim.api.nvim_create_autocmd('BufWritePre', {
            buffer = bufnr,
            callback = function()
                -- Разкоментирайте за автоматично форматиране:
                -- vim.lsp.buf.format({ async = false })
            end,
        })
    end

    -- Подсветка на референции при задържане на курсора
    if client.supports_method('textDocument/documentHighlight') then
        local highlight_group = vim.api.nvim_create_augroup('ZharLspHighlight', { clear = false })
        vim.api.nvim_clear_autocmds({ buffer = bufnr, group = highlight_group })
        vim.api.nvim_create_autocmd({ 'CursorHold', 'CursorHoldI' }, {
            buffer = bufnr,
            group = highlight_group,
            callback = vim.lsp.buf.document_highlight,
        })
        vim.api.nvim_create_autocmd({ 'CursorMoved', 'CursorMovedI' }, {
            buffer = bufnr,
            group = highlight_group,
            callback = vim.lsp.buf.clear_references,
        })
    end

    vim.notify('ЖАР LSP свързан с ' .. vim.api.nvim_buf_get_name(bufnr), vim.log.levels.INFO)
end

-- Capabilities с поддръжка за snippets
local capabilities = vim.lsp.protocol.make_client_capabilities()

-- Добавяне на nvim-cmp capabilities ако е наличен
local has_cmp_lsp, cmp_lsp = pcall(require, 'cmp_nvim_lsp')
if has_cmp_lsp then
    capabilities = cmp_lsp.default_capabilities(capabilities)
end

-- Setup на LSP
function M.setup(opts)
    opts = opts or {}
    
    lspconfig.zhar_lsp.setup({
        cmd = opts.cmd or { 'zhar_lsp' },
        on_attach = opts.on_attach or on_attach,
        capabilities = opts.capabilities or capabilities,
        settings = opts.settings or {},
        flags = {
            debounce_text_changes = 150,
        },
    })
end

-- Автоматично разпознаване на .zhar файлове
vim.filetype.add({
    extension = {
        zhar = 'zhar',
        ['жар'] = 'zhar',
    },
})

-- Syntax highlighting (basic)
vim.api.nvim_create_autocmd('FileType', {
    pattern = 'zhar',
    callback = function()
        -- Bulgarian keywords
        vim.cmd([[
            syntax keyword zharKeyword ако иначе тогава докато за в край функция връщай нека константа клас нов импортирай опитай хвани накрая хвърли
            syntax keyword zharBoolean истина лъжа
            syntax keyword zharNull неопределено нищо празно
            syntax keyword zharOperator и или не
            syntax keyword zharBuiltin печат покажи вход дължина тип низ число цяло реално булев
            
            syntax match zharComment "#.*$"
            syntax region zharBlockComment start="(\*" end="\*)"
            syntax region zharString start='"' end='"'
            syntax region zharString start="'" end="'"
            syntax match zharNumber "\<\d\+\>"
            syntax match zharNumber "\<\d\+\.\d\+\>"
            
            highlight link zharKeyword Keyword
            highlight link zharBoolean Boolean
            highlight link zharNull Constant
            highlight link zharOperator Operator
            highlight link zharBuiltin Function
            highlight link zharComment Comment
            highlight link zharBlockComment Comment
            highlight link zharString String
            highlight link zharNumber Number
        ]])
    end,
})

-- Diagnostic конфигурация
vim.diagnostic.config({
    virtual_text = {
        prefix = '●',
        source = 'if_many',
    },
    signs = true,
    underline = true,
    update_in_insert = false,
    severity_sort = true,
    float = {
        border = 'rounded',
        source = 'always',
        header = 'ЖАР Diagnostics',
    },
})

-- Diagnostic signs
local signs = { Error = '✖', Warn = '⚠', Hint = '💡', Info = 'ℹ' }
for type, icon in pairs(signs) do
    local hl = 'DiagnosticSign' .. type
    vim.fn.sign_define(hl, { text = icon, texthl = hl, numhl = hl })
end

-- Автоматичен setup при require
M.setup()

vim.notify('ЖАР Language Server v2.3.0 конфигуриран', vim.log.levels.INFO)

return M
