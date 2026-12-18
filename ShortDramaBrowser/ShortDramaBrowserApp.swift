import SwiftUI

@main
struct ShortDramaBrowserApp: App {
    private let homeSite = DramaSite(
        id: "heirdrama",
        name: "HeirDrama",
        detail: "Browse short dramas on HeirDrama",
        url: URL(string: "https://heirdrama.com/")!
    )

    var body: some Scene {
        WindowGroup {
            DramaWebView(site: homeSite)
        }
    }
}
