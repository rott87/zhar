import * as vscode from 'vscode';
import * as path from 'path';
import { LanguageClient, LanguageClientOptions, ServerOptions, TransportKind } from 'vscode-languageclient/node';

let client: LanguageClient;

export function activate(context: vscode.ExtensionContext) {
    // Get language server path from configuration
    const config = vscode.workspace.getConfiguration('zhar');
    const serverPath = config.get<string>('languageServerPath', 'zhar_lsp');
    
    // If server path is relative, resolve it
    const serverCommand = serverPath.startsWith('/') || serverPath.startsWith('\\') 
        ? serverPath 
        : path.join(context.extensionPath, '..', '..', serverPath);
    
    // Server options
    const serverOptions: ServerOptions = {
        run: { command: serverCommand, transport: TransportKind.stdio },
        debug: { command: serverCommand, transport: TransportKind.stdio }
    };
    
    // Client options
    const clientOptions: LanguageClientOptions = {
        documentSelector: [{ scheme: 'file', language: 'zhar' }],
        synchronize: {
            fileEvents: vscode.workspace.createFileSystemWatcher('**/*.zhar')
        }
    };
    
    // Create language client
    client = new LanguageClient(
        'zharLanguageServer',
        'ЖАР Language Server',
        serverOptions,
        clientOptions
    );
    
    // Start client
    client.start();
    
    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('zhar.restartServer', () => {
            client.restart();
        })
    );
}

export function deactivate(): Thenable<void> | undefined {
    if (!client) {
        return undefined;
    }
    return client.stop();
}

