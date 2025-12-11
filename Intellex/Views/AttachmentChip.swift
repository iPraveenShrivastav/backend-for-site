import SwiftUI

struct AttachmentChip: View {
    let attachment: Attachment
    let onRemove: (() -> Void)?
    let onTap: (() -> Void)?
    var showRemoveButton: Bool = true
    
    var body: some View {
        HStack(spacing: 6) {
            Image(systemName: attachment.mimeType.contains("pdf") ? "doc.fill" : "doc.text.fill")
                .font(.caption)
                .foregroundColor(.accentColor)
            
            Text(attachment.filename)
                .font(.caption)
                .fontWeight(.medium)
                .lineLimit(1)
                .truncationMode(.middle)
                .foregroundColor(.primary)
            
            if showRemoveButton, let onRemove = onRemove {
                Button(action: onRemove) {
                    Image(systemName: "xmark.circle.fill")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                .buttonStyle(.plain)
            }
        }
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(Color(.systemGray5))
        .cornerRadius(8)
        .contentShape(Rectangle())
        .onTapGesture { onTap?() }
    }
}

