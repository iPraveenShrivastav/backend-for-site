import SwiftUI

struct MessageBubble: View {
    let message: ChatBubbleMessage
    
    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            if message.sender == .assistant {
                VStack(alignment: .leading, spacing: 4) {
                    bubbleContent
                    if let sources = message.sources, !sources.isEmpty {
                        sourcesView(sources)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            } else {
                Spacer()
                VStack(alignment: .trailing, spacing: 8) {
                    if let attachments = message.attachments, !attachments.isEmpty {
                        VStack(alignment: .trailing, spacing: 6) {
                            ForEach(attachments) { attachment in
                                AttachmentChip(
                                    attachment: attachment,
                                    onRemove: nil,
                                    onTap: nil,
                                    showRemoveButton: false
                                )
                            }
                        }
                    }
                    bubbleContent
                }
                .frame(maxWidth: UIScreen.main.bounds.width * 0.75, alignment: .trailing)
            }
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 6)
    }
    
    private var bubbleContent: some View {
        Text(message.text)
            .font(.body)
            .foregroundColor(.primary)
            .padding(.horizontal, 16)
            .padding(.vertical, 12)
            .background(bubbleBackgroundColor)
            .cornerRadius(18)
            .textSelection(.enabled)
    }
    
    private var bubbleBackgroundColor: Color {
        message.sender == .assistant ? .assistantBubble : .userBubble
    }
    
    private func sourcesView(_ sources: [String]) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            ForEach(sources, id: \.self) { source in
                HStack(spacing: 4) {
                    Image(systemName: "doc.text.fill")
                        .font(.caption2)
                        .foregroundColor(.secondary)
                    Text("Source: \(source)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
        }
        .padding(.leading, 4)
    }
}

