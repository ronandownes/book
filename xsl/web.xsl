<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:import href="core/pretext-html.xsl"/>

  <!-- The counting app reports its content height as pupils change modes and open controls. -->
  <xsl:template match="interactive[@xml:id='looking-counting-app']" mode="iframe-interactive">
    <xsl:apply-imports/>
    <script>
      (() => {
        const frame = document.currentScript.parentElement.querySelector("iframe");
        const origin = new URL(frame.src).origin;
        window.addEventListener("message", (event) => {
          if (event.origin !== origin || event.source !== frame.contentWindow) return;
          const size = event.data;
          if (size?.type !== "wcm-count-height" || !Number.isFinite(size.height) || size.height &lt; 1) return;
          frame.style.height = Math.ceil(size.height) + "px";
        });
      })();
    </script>
  </xsl:template>

  <!-- The part summary emits its permalink immediately after the chapter links. -->
  <xsl:template match="part[@xml:id='part-jc-statistics' or @xml:id='part-lc-ol-statistics' or @xml:id='part-lc-hl-statistics']" mode="permalink">
    <div id="local-rainfall" class="rainfall-activity">
      <xsl:choose>
        <xsl:when test="@xml:id='part-lc-ol-statistics'">
          <p>Choose six months at one station. Calculate the range and the mean monthly rainfall. Check your mean against the chart.</p>
        </xsl:when>
        <xsl:when test="@xml:id='part-lc-hl-statistics'">
          <p>Compare December to February at the same station for three winters. How much does the total vary? What further evidence would you need before drawing a conclusion about the local climate?</p>
        </xsl:when>
      </xsl:choose>
      <iframe title="Rainfall at my local weather station" src="https://ronandownes.github.io/apps/statistics/local-rainfall/"
              width="100%" height="690" style="border:0;display:block;width:100%" loading="lazy"
              data-dark-mode-enabled="true"></iframe>
      <p><a href="https://ronandownes.github.io/apps/statistics/local-rainfall/">Open the rainfall chart on its own</a></p>
    </div>
    <xsl:apply-imports/>
  </xsl:template>
</xsl:stylesheet>
