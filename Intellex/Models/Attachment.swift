import Foundation
import UIKit

struct Attachment: Identifiable, Equatable {
    let id: UUID
    let fileURL: URL
    let filename: String
    let thumbnail: UIImage?
    let mimeType: String
    let pageCount: Int?
    
    init(
        id: UUID = UUID(),
        fileURL: URL,
        filename: String,
        thumbnail: UIImage? = nil,
        mimeType: String,
        pageCount: Int? = nil
    ) {
        self.id = id
        self.fileURL = fileURL
        self.filename = filename
        self.thumbnail = thumbnail
        self.mimeType = mimeType
        self.pageCount = pageCount
    }
    
    static func == (lhs: Attachment, rhs: Attachment) -> Bool {
        lhs.id == rhs.id
    }
}

