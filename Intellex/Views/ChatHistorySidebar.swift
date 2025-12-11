import SwiftUI

struct ChatHistorySidebar: View {
    @Binding var conversations: [Conversation]
    @Binding var selectedConversationId: UUID?
    let onNewChat: () -> Void
    let onSelectConversation: (Conversation) -> Void
    let onDeleteConversation: (Conversation) -> Void
    @Binding var isPresented: Bool
    
    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                Button(action: {
                    onNewChat()
                    isPresented = false
                }) {
                    HStack {
                        Image(systemName: "square.and.pencil")
                            .font(.title3)
                        Text("New Chat")
                            .font(.headline)
                        Spacer()
                    }
                    .padding()
                    .background(Color.accentColor.opacity(0.1))
                    .cornerRadius(12)
                }
                .buttonStyle(.plain)
                .padding()
                
                Divider()
                
                ScrollView {
                    LazyVStack(spacing: 8) {
                        ForEach(sortedConversations) { conversation in
                            ChatHistoryRow(
                                conversation: conversation,
                                isSelected: conversation.id == selectedConversationId,
                                onSelect: {
                                    onSelectConversation(conversation)
                                    isPresented = false
                                },
                                onDelete: {
                                    onDeleteConversation(conversation)
                                }
                            )
                        }
                    }
                    .padding()
                }
            }
            .navigationTitle("Chat History")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Done") {
                        isPresented = false
                    }
                }
            }
        }
    }
    
    private var sortedConversations: [Conversation] {
        conversations.sorted { $0.updatedAt > $1.updatedAt }
    }
}

struct ChatHistoryRow: View {
    let conversation: Conversation
    let isSelected: Bool
    let onSelect: () -> Void
    let onDelete: () -> Void
    
    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(conversation.autoTitle)
                    .font(.subheadline)
                    .fontWeight(isSelected ? .semibold : .regular)
                    .lineLimit(2)
                    .foregroundColor(.primary)
                
                Text(timeAgoString(from: conversation.updatedAt))
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            Spacer()
            
            Button(action: onDelete) {
                Image(systemName: "trash")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .buttonStyle(.plain)
        }
        .padding()
        .background(isSelected ? Color.accentColor.opacity(0.1) : Color(.secondarySystemBackground))
        .cornerRadius(10)
        .contentShape(Rectangle())
        .onTapGesture(perform: onSelect)
    }
    
    private func timeAgoString(from date: Date) -> String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .abbreviated
        return formatter.localizedString(for: date, relativeTo: Date())
    }
}

