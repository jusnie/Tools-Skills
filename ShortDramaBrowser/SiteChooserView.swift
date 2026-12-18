import SwiftUI

struct DramaSite: Identifiable {
    let id: String
    let name: String
    let detail: String
    let url: URL
}

private let sites: [DramaSite] = [
    DramaSite(
        id: "shorts",
        name: "Shorts",
        detail: "Official short-drama service · browser viewing",
        url: URL(string: "https://www.shorts-drama.com/")!
    ),
    DramaSite(
        id: "streaming-verticals",
        name: "Streaming Verticals",
        detail: "Short dramas in the official YouTube player",
        url: URL(string: "https://www.streamingverticals.com/")!
    )
]

struct SiteChooserView: View {
    @State private var selectedSite: DramaSite?

    var body: some View {
        NavigationStack {
            List(sites) { site in
                Button {
                    selectedSite = site
                } label: {
                    VStack(alignment: .leading, spacing: 6) {
                        Text(site.name)
                            .font(.headline)
                            .foregroundStyle(.primary)
                        Text(site.detail)
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.vertical, 5)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
            }
            .navigationTitle("Short Dramas")
            .safeAreaInset(edge: .bottom) {
                Text("Third-party sites may show ads or require an account. This app does not remove them.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(.bar)
            }
            .fullScreenCover(item: $selectedSite) { site in
                DramaWebView(site: site)
            }
        }
    }
}
