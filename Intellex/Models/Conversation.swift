import Foundation

struct Conversation: Identifiable, Equatable {
    let id: UUID
    var title: String
    var messages: [ChatBubbleMessage]
    var createdAt: Date
    var updatedAt: Date
    
    init(
        id: UUID = UUID(),
        title: String = "New Chat",
        messages: [ChatBubbleMessage] = [],
        createdAt: Date = Date(),
        updatedAt: Date = Date()
    ) {
        self.id = id
        self.title = title
        self.messages = messages
        self.createdAt = createdAt
        self.updatedAt = updatedAt
    }
    
    var autoTitle: String {
        if let firstUserMessage = messages.first(where: { $0.sender == .user }) {
            let truncated = String(firstUserMessage.text.prefix(40))
            return truncated.count < firstUserMessage.text.count ? truncated + "..." : truncated
        }
        return "New Chat"
    }
}

