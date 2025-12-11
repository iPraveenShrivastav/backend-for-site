import Foundation
import SwiftUI
import Combine

@MainActor
final class CombinedChatViewModel: ObservableObject {
    @Published var messages: [ChatBubbleMessage] = []
    @Published var inputText: String = ""
    @Published var attachments: [Attachment] = []
    @Published var isProcessing: Bool = false
    @Published var showFileImporter: Bool = false
    @Published var errorMessage: String?
    @Published var conversations: [Conversation] = []
    @Published var currentConversationId: UUID?
    @Published var uploadStatus: String = ""
    @Published var uploadedFiles: [String] = []
    var logoutAction: (() -> Void)?
    
    let maxAttachments = 3
    let quickActions: [QuickAction] = [
        QuickAction(title: "Find Your Informations"),
    ]
    
    private var apiClient: APIClient
    private let storageKey = "chat_conversations_v1"
    
    init(apiClient: APIClient) {
        self.apiClient = apiClient
        loadConversations()
        if conversations.isEmpty {
            startNewConversation()
        } else if let latest = conversations.sorted(by: { $0.updatedAt > $1.updatedAt }).first {
            loadConversation(latest)
        }
    }
    
    func updateClient(_ client: APIClient) {
        self.apiClient = client
    }
    
    var canSend: Bool {
        !inputText.isBlankOrEmpty && !isProcessing
    }
    
    var hasMessages: Bool {
        !messages.isEmpty
    }
    
    func handleQuickAction(_ action: QuickAction) {
        inputText = action.payload ?? action.title
    }
    
    func attachFile(url: URL) {
        guard attachments.count < maxAttachments else {
            errorMessage = "Maximum \(maxAttachments) documents allowed."
            return
        }
        
        Task {
            guard let newAttachment = await FileHelpers.createAttachment(from: url) else {
                errorMessage = "Unable to process the selected file."
                return
            }
            attachments = [newAttachment]
            await ingest(attachment: newAttachment)
        }
    }
    
    private func ingest(attachment: Attachment) async {
        isProcessing = true
        errorMessage = nil
        do {
            let response = try await apiClient.uploadDocument(fileURL: attachment.fileURL)
            uploadStatus = "Uploaded \(response.filename) (\(response.chunks_created) chunks)"
            uploadedFiles.removeAll { $0 == response.filename }
            uploadedFiles.append(response.filename)
        } catch {
            errorMessage = error.localizedDescription
            uploadStatus = "Upload failed"
        }
        isProcessing = false
    }
    
    func removeAttachment(_ attachment: Attachment) {
        attachments.removeAll { $0.id == attachment.id }
    }
    
    func sendMessage() {
        guard canSend else { return }
        let messageText = inputText.trimmingCharacters(in: .whitespacesAndNewlines)
        let currentAttachments = attachments
        
        let userMessage = ChatBubbleMessage(
            text: messageText,
            sender: .user,
            timestamp: Date(),
            sources: nil,
            attachments: currentAttachments.isEmpty ? nil : currentAttachments
        )
        messages.append(userMessage)
        
        inputText = ""
        attachments.removeAll()
        isProcessing = true
        errorMessage = nil
        
        Task {
            do {
                let response = try await apiClient.chat(query: messageText, history: backendHistory)
                let sources = response.citations.map { $0.source }
                let assistantMessage = ChatBubbleMessage(
                    text: response.answer,
                    sender: .assistant,
                    timestamp: Date(),
                    sources: sources
                )
                messages.append(assistantMessage)
                saveCurrentConversation()
            } catch {
                errorMessage = error.localizedDescription
            }
            isProcessing = false
        }
    }
    
    func clearConversation() {
        messages.removeAll()
        inputText = ""
        attachments.removeAll()
        isProcessing = false
        errorMessage = nil
    }
    
    func openFilePicker() {
        showFileImporter = true
    }
    
    func previewAttachment(_ attachment: Attachment) {
        // hook for QuickLook if desired
    }
    
    func startNewConversation() {
        let newConversation = Conversation()
        conversations.append(newConversation)
        currentConversationId = newConversation.id
        messages.removeAll()
        inputText = ""
        attachments.removeAll()
    }
    
    func loadConversation(_ conversation: Conversation) {
        currentConversationId = conversation.id
        messages = conversation.messages
        inputText = ""
        attachments.removeAll()
    }
    
    func deleteConversation(_ conversation: Conversation) {
        conversations.removeAll { $0.id == conversation.id }
        if currentConversationId == conversation.id {
            if let first = conversations.first {
                loadConversation(first)
            } else {
                startNewConversation()
            }
        }
        saveConversations()
    }
    
    private func saveCurrentConversation() {
        guard let currentId = currentConversationId,
              let index = conversations.firstIndex(where: { $0.id == currentId }) else { return }
        
        conversations[index].messages = messages
        conversations[index].updatedAt = Date()
        if conversations[index].title == "New Chat" && !messages.isEmpty {
            conversations[index].title = conversations[index].autoTitle
        }
        saveConversations()
    }
    
    private var backendHistory: [ChatMessage] {
        messages.map { msg in
            ChatMessage(role: msg.sender == .user ? "user" : "assistant", content: msg.text)
        }
    }

    // MARK: - Persistence
    private struct StoredMessage: Codable {
        let id: UUID
        let text: String
        let sender: String
        let timestamp: Date
        let sources: [String]?
    }
    
    private struct StoredConversation: Codable {
        let id: UUID
        var title: String
        var messages: [StoredMessage]
        var createdAt: Date
        var updatedAt: Date
    }
    
    private func saveConversations() {
        let stored: [StoredConversation] = conversations.map { conv in
            StoredConversation(
                id: conv.id,
                title: conv.title,
                messages: conv.messages.map { msg in
                    StoredMessage(
                        id: msg.id,
                        text: msg.text,
                        sender: msg.sender == .user ? "user" : "assistant",
                        timestamp: msg.timestamp,
                        sources: msg.sources
                    )
                },
                createdAt: conv.createdAt,
                updatedAt: conv.updatedAt
            )
        }
        if let data = try? JSONEncoder().encode(stored) {
            UserDefaults.standard.set(data, forKey: storageKey)
        }
    }
    
    private func loadConversations() {
        guard let data = UserDefaults.standard.data(forKey: storageKey),
              let stored = try? JSONDecoder().decode([StoredConversation].self, from: data) else {
            conversations = []
            return
        }
        conversations = stored.map { sc in
            Conversation(
                id: sc.id,
                title: sc.title,
                messages: sc.messages.map { sm in
                    ChatBubbleMessage(
                        id: sm.id,
                        text: sm.text,
                        sender: sm.sender == "user" ? .user : .assistant,
                        timestamp: sm.timestamp,
                        sources: sm.sources,
                        attachments: nil
                    )
                },
                createdAt: sc.createdAt,
                updatedAt: sc.updatedAt
            )
        }
    }
}

