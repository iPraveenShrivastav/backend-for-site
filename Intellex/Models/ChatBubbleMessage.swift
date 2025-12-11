import Foundation

struct ChatBubbleMessage: Identifiable, Equatable {
    let id: UUID
    let text: String
    let sender: Sender
    let timestamp: Date
    let sources: [String]?
    let attachments: [Attachment]?
    
    enum Sender: Equatable {
        case user
        case assistant
    }
    
    init(
        id: UUID = UUID(),
        text: String,
        sender: Sender,
        timestamp: Date = Date(),
        sources: [String]? = nil,
        attachments: [Attachment]? = nil
    ) {
        self.id = id
        self.text = text
        self.sender = sender
        self.timestamp = timestamp
        self.sources = sources
        self.attachments = attachments
    }
}

