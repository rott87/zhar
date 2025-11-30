import * as vscode from 'vscode';
import * as path from 'path';
import * as fs from 'fs';
import { 
    LanguageClient, 
    LanguageClientOptions, 
    ServerOptions, 
    TransportKind,
    State
} from 'vscode-languageclient/node';

let client: LanguageClient;
let outputChannel: vscode.OutputChannel;
let statusBarItem: vscode.StatusBarItem;

export function activate(context: vscode.ExtensionContext) {
    // Create output channel for logging
    outputChannel = vscode.window.createOutputChannel('ЖАР Language Server');
    
    // Create status bar item
    statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
    statusBarItem.command = 'zhar.showServerStatus';
    context.subscriptions.push(statusBarItem);
    
    // Get language server path from configuration
    const config = vscode.workspace.getConfiguration('zhar');
    let serverPath = config.get<string>('languageServerPath', 'zhar_lsp');
    
    // Resolve server path
    const resolvedServerPath = resolveServerPath(serverPath, context.extensionPath);
    
    if (!resolvedServerPath) {
        vscode.window.showErrorMessage(
            'ЖАР Language Server не е намерен. Моля, инсталирайте го или настройте пътя в zhar.languageServerPath'
        );
        outputChannel.appendLine(`❌ Server not found at: ${serverPath}`);
        return;
    }
    
    outputChannel.appendLine(`✅ Using server: ${resolvedServerPath}`);
    
    // Server options
    const serverOptions: ServerOptions = {
        run: { 
            command: resolvedServerPath, 
            transport: TransportKind.stdio,
            options: { env: process.env }
        },
        debug: { 
            command: resolvedServerPath, 
            transport: TransportKind.stdio,
            options: { env: process.env }
        }
    };
    
    // Client options
    const clientOptions: LanguageClientOptions = {
        documentSelector: [
            { scheme: 'file', language: 'zhar' },
            { scheme: 'untitled', language: 'zhar' }
        ],
        synchronize: {
            fileEvents: vscode.workspace.createFileSystemWatcher('**/*.zhar')
        },
        outputChannel: outputChannel,
        markdown: {
            isTrusted: true
        }
    };
    
    // Create language client
    client = new LanguageClient(
        'zharLanguageServer',
        'ЖАР Language Server',
        serverOptions,
        clientOptions
    );
    
    // Handle client state changes
    client.onDidChangeState((event) => {
        updateStatusBar(event.newState);
        
        if (event.newState === State.Running) {
            outputChannel.appendLine('✅ ЖАР Language Server стартиран');
        } else if (event.newState === State.Stopped) {
            outputChannel.appendLine('⚠️ ЖАР Language Server спрян');
        }
    });
    
    // Start client
    client.start().then(() => {
        outputChannel.appendLine('🚀 ЖАР Language Server инициализиран успешно');
    }).catch((error) => {
        outputChannel.appendLine(`❌ Грешка при стартиране: ${error}`);
        vscode.window.showErrorMessage(`ЖАР Language Server грешка: ${error}`);
    });
    
    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('zhar.restartServer', async () => {
            outputChannel.appendLine('🔄 Рестартиране на сървъра...');
            await client.restart();
            vscode.window.showInformationMessage('ЖАР Language Server рестартиран');
        }),
        
        vscode.commands.registerCommand('zhar.stopServer', async () => {
            await client.stop();
            vscode.window.showInformationMessage('ЖАР Language Server спрян');
        }),
        
        vscode.commands.registerCommand('zhar.showServerStatus', () => {
            const state = client.state;
            const statusMessage = state === State.Running 
                ? '✅ Сървърът работи' 
                : '❌ Сървърът не работи';
            vscode.window.showInformationMessage(`ЖАР Language Server: ${statusMessage}`);
        }),
        
        vscode.commands.registerCommand('zhar.formatDocument', async () => {
            const editor = vscode.window.activeTextEditor;
            if (editor && editor.document.languageId === 'zhar') {
                await vscode.commands.executeCommand('editor.action.formatDocument');
                vscode.window.showInformationMessage('Документът е форматиран');
            } else {
                vscode.window.showWarningMessage('Отворете .zhar файл за форматиране');
            }
        }),
        
        vscode.commands.registerCommand('zhar.showOutput', () => {
            outputChannel.show();
        }),
        
        vscode.commands.registerCommand('zhar.runFile', async () => {
            const editor = vscode.window.activeTextEditor;
            if (editor && editor.document.languageId === 'zhar') {
                // Save file first
                await editor.document.save();
                
                // Run with zhar interpreter
                const filePath = editor.document.uri.fsPath;
                const terminal = vscode.window.createTerminal('ЖАР');
                terminal.show();
                terminal.sendText(`python3 -m cli.zhar run "${filePath}"`);
            } else {
                vscode.window.showWarningMessage('Отворете .zhar файл за изпълнение');
            }
        })
    );
    
    // Update status bar
    updateStatusBar(State.Starting);
    
    // Log activation
    outputChannel.appendLine('🎉 ЖАР разширението е активирано');
}

function resolveServerPath(serverPath: string, extensionPath: string): string | null {
    // Check if absolute path
    if (path.isAbsolute(serverPath) && fs.existsSync(serverPath)) {
        return serverPath;
    }
    
    // Check common locations
    const possiblePaths = [
        serverPath,  // Current directory or PATH
        path.join(extensionPath, serverPath),
        path.join(extensionPath, '..', serverPath),
        path.join(extensionPath, '..', '..', serverPath),
        path.join(extensionPath, '..', '..', 'lsp', 'target', 'release', 'zhar_lsp'),
        '/usr/local/bin/zhar_lsp',
        '/usr/bin/zhar_lsp',
        path.join(process.env.HOME || '', '.local', 'bin', 'zhar_lsp')
    ];
    
    for (const p of possiblePaths) {
        if (fs.existsSync(p)) {
            return p;
        }
    }
    
    // Try to find in PATH
    const pathDirs = (process.env.PATH || '').split(path.delimiter);
    for (const dir of pathDirs) {
        const fullPath = path.join(dir, 'zhar_lsp');
        if (fs.existsSync(fullPath)) {
            return fullPath;
        }
    }
    
    return null;
}

function updateStatusBar(state: State) {
    switch (state) {
        case State.Running:
            statusBarItem.text = '$(check) ЖАР';
            statusBarItem.tooltip = 'ЖАР Language Server работи';
            statusBarItem.backgroundColor = undefined;
            break;
        case State.Starting:
            statusBarItem.text = '$(sync~spin) ЖАР';
            statusBarItem.tooltip = 'ЖАР Language Server се стартира...';
            statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.warningBackground');
            break;
        case State.Stopped:
            statusBarItem.text = '$(error) ЖАР';
            statusBarItem.tooltip = 'ЖАР Language Server е спрян';
            statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.errorBackground');
            break;
    }
    statusBarItem.show();
}

export function deactivate(): Thenable<void> | undefined {
    if (statusBarItem) {
        statusBarItem.dispose();
    }
    if (outputChannel) {
        outputChannel.dispose();
    }
    if (!client) {
        return undefined;
    }
    return client.stop();
}
