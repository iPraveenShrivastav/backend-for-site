import Foundation

struct QuickAction: Identifiable, Equatable {
    let id: UUID
    let title: String
    let payload: String?
    
    init(id: UUID = UUID(), title: String, payload: String? = nil) {
        self.id = id
        self.title = title
        self.payload = payload ?? title
    }
}

