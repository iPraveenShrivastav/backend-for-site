import SwiftUI

struct SettingsView: View {
    @Environment(\.dismiss) private var dismiss
    @State private var tempURL: String
    var onSave: (String) -> Void
    
    init(baseURL: String, onSave: @escaping (String) -> Void) {
        _tempURL = State(initialValue: baseURL)
        self.onSave = onSave
    }
    
    var body: some View {
        NavigationStack {
            Form {
                Section(header: Text("Backend Base URL")) {
                    TextField("http://localhost:8000", text: $tempURL)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                }
                
                Section(footer: Text("Make sure the backend is running and reachable from your device/simulator.")) {
                    Button("Save") {
                        onSave(tempURL.trimmingCharacters(in: .whitespacesAndNewlines))
                        dismiss()
                    }
                }
            }
            .navigationTitle("Settings")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
    }
}

