import SwiftUI
import UniformTypeIdentifiers

struct CombinedChatView: View {
    @ObservedObject var viewModel: CombinedChatViewModel
    @StateObject private var keyboardGuardian = KeyboardGuardian()
    @FocusState private var isInputFocused: Bool
    @Namespace private var bottomID
    @State private var showChatHistory = false
    @State private var showFiles = false
    
    var body: some View {
        ZStack {
            Color(.systemBackground).ignoresSafeArea()
            VStack(spacing: 0) {
                headerView
                    .padding(.top, 8)
                ScrollViewReader { proxy in
                    ScrollView {
                        VStack(spacing: 0) {
                            if !viewModel.hasMessages {
                                greetingSection
                                    .padding(.top, 40)
                                    .padding(.bottom, 24)
                                quickActionsSection
                                    .padding(.bottom, 32)
                            }
                            
                            if viewModel.hasMessages {
                                LazyVStack(spacing: 12) {
                                    ForEach(viewModel.messages) { message in
                                        MessageBubble(message: message)
                                            .id(message.id)
                                    }
                                }
                                .padding(.top, 16)
                                .padding(.bottom, 16)
                            }
                            
                            if let error = viewModel.errorMessage {
                                Text(error)
                                    .foregroundColor(.red)
                                    .font(.footnote)
                                    .padding(.horizontal, 16)
                            }
                            
                            Color.clear.frame(height: 1).id(bottomID)
                        }
                    }
                    .onChange(of: viewModel.messages.count) { _ in scrollToBottom(proxy: proxy) }
                    .onChange(of: keyboardGuardian.keyboardHeight) { _ in scrollToBottom(proxy: proxy) }
                    .onTapGesture { isInputFocused = false }
                }
                
                ComposeBar(
                    text: $viewModel.inputText,
                    attachments: $viewModel.attachments,
                    isFocused: $isInputFocused,
                    onAttach: viewModel.openFilePicker,
                    onRemoveAttachment: viewModel.removeAttachment,
                    onSend: viewModel.sendMessage,
                    onPreviewAttachment: { _ in }
                )
            }
        }
        .fileImporter(
            isPresented: $viewModel.showFileImporter,
            allowedContentTypes: [.pdf, .plainText],
            allowsMultipleSelection: false
        ) { result in
            handleFileImportResult(result)
        }
        .animation(.easeInOut(duration: 0.25), value: keyboardGuardian.keyboardHeight)
        .sheet(isPresented: $showChatHistory) {
            ChatHistorySidebar(
                conversations: $viewModel.conversations,
                selectedConversationId: $viewModel.currentConversationId,
                onNewChat: { viewModel.startNewConversation() },
                onSelectConversation: { viewModel.loadConversation($0) },
                onDeleteConversation: { viewModel.deleteConversation($0) },
                isPresented: $showChatHistory
            )
        }
        .sheet(isPresented: $showFiles) {
            NavigationView {
                List {
                    if viewModel.uploadedFiles.isEmpty {
                        Text("No files uploaded yet")
                            .foregroundColor(.secondary)
                    } else {
                        ForEach(viewModel.uploadedFiles, id: \.self) { file in
                            Text(file)
                        }
                    }
                }
                .navigationTitle("Uploaded Files")
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Close") { showFiles = false }
                    }
                }
            }
            .presentationDetents([.medium, .large])
        }
    }
    
    private var headerView: some View {
        HStack {
            Menu {
                Button(role: .destructive) {
                    viewModel.logoutAction?()
                } label: {
                    Label("Sign Out", systemImage: "rectangle.portrait.and.arrow.right")
                }
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "person.crop.circle")
                        .font(.title2)
                        .foregroundColor(.secondary)
                        .accessibilityLabel("Profile")
                    
                    Text("Hello!")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
            }
            .accessibilityLabel("Profile menu")
            
            Spacer()
            
            Button(action: { showChatHistory = true }) {
                Image(systemName: "ellipsis.circle")
                    .font(.title2)
                    .foregroundColor(.secondary)
            }
            .accessibilityLabel("Chat History")

            Button(action: { showFiles = true }) {
                Image(systemName: "tray.full")
                    .font(.title2)
                    .foregroundColor(.secondary)
            }
            .accessibilityLabel("Uploaded Files")
        }
        .padding(.horizontal, 16)
    }
    
    private var greetingSection: some View {
        VStack(spacing: 12) {
            Text("How can I help you?")
                .font(.system(size: 32, weight: .semibold))
                .multilineTextAlignment(.center)
        }
        .padding(.horizontal, 32)
    }
    
    private var quickActionsSection: some View {
        HStack(spacing: 12) {
            ForEach(viewModel.quickActions) { action in
                QuickActionChip(action: action) {
                    viewModel.handleQuickAction(action)
                    isInputFocused = true
                }
                .frame(maxWidth: .infinity)
            }
        }
        .padding(.horizontal, 16)
    }
    
    private func scrollToBottom(proxy: ScrollViewProxy) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {
            withAnimation(.easeOut(duration: 0.3)) {
                proxy.scrollTo(bottomID, anchor: .bottom)
            }
        }
    }
    
    private func handleFileImportResult(_ result: Result<[URL], Error>) {
        switch result {
        case .success(let urls):
            guard let url = urls.first else { return }
            viewModel.attachFile(url: url)
        case .failure(let error):
            viewModel.errorMessage = "Failed to import file: \(error.localizedDescription)"
        }
    }
}

