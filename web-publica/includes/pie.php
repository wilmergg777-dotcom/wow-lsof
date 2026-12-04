<?php /** MC4 — Web pública · Pie común */ ?>
</main>
<footer class="pie">
  <div class="pie-dentro">
    <div>
      <strong>MC4 · SERVIDOR PRIVADO</strong><br>
      Servidor no oficial mantenido por la comunidad. No afiliado a Gameloft.<br>
      Modern Combat 4: Zero Hour es propiedad de Gameloft.
    </div>
    <div class="pie-enlaces">
      <a href="partidas.php">Partidas en vivo</a>
      <a href="jugadores.php">Jugadores</a>
      <a href="<?= limpiar($cfg['url_apk'] ?? '#') ?>" download>Descargar APK</a>
    </div>
  </div>
</footer>
<script src="assets/app.js"></script>
</body>
</html>
