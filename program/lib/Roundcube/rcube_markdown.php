<?php

/*
 +-----------------------------------------------------------------------+
 | This file is part of the Roundcube Webmail client                     |
 |                                                                       |
 | Copyright (C) The Roundcube Dev Team                                  |
 |                                                                       |
 | Licensed under the GNU General Public License version 3 or            |
 | any later version with exceptions for skins & plugins.                |
 | See the README file for a full license statement.                     |
 |                                                                       |
 | PURPOSE:                                                              |
 |   Helper class to convert Markdown text to HTML format                |
 |                                                                       |
 +-----------------------------------------------------------------------+
 */

use League\CommonMark\Environment\Environment;
use League\CommonMark\Extension\CommonMark\CommonMarkCoreExtension;
use League\CommonMark\Extension\GithubFlavoredMarkdownExtension;
use League\CommonMark\GithubFlavoredMarkdownConverter;
use League\CommonMark\MarkdownConverter;

/**
 * Class for Markdown to HTML conversion
 */
class rcube_markdown
{
    public static function to_html(string $markdown): string
    {
        $converter = self::converter();

        if (method_exists($converter, 'convertToHtml')) {
            // CommonMark 1.x
            return (string) $converter->convertToHtml($markdown);
        }

        // CommonMark 2.x: convert() returns a RenderedContent object
        return (string) $converter->convert($markdown);
    }

    protected static function converter()
    {
        // Some settings for security.
        $config = [
            'html_input' => 'strip',
            'allow_unsafe_links' => false,
        ];

        if (class_exists('League\CommonMark\Environment\Environment')) {
            // CommonMark 2.x (the Environment class moved to a sub-namespace in 2.0)
            $environment = new Environment($config);
            $environment->addExtension(new CommonMarkCoreExtension());
            // GFM bundles some commonly used syntax extensions as well as protects against some raw HTML elements that can
            // breaks things easily.
            $environment->addExtension(new GithubFlavoredMarkdownExtension());

            return new MarkdownConverter($environment);
        }

        // CommonMark 1.x: GithubFlavoredMarkdownConverter already bundles the GFM environment
        return new GithubFlavoredMarkdownConverter($config);
    }
}
